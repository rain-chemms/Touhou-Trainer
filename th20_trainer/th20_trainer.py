#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Touhou Trainer —— TH20 / TH18 / TH16 / TH15 / TH17 / TH14 / TH13 / TH12 / TH11 / TH10 / TH08 / TH07 / TH06 的内存修改工具（带 GUI）。

TH20（锦上京 ver 1.00c）功能：
  * 读取/设置 当前火力（0～4.00P，同时决定弹幕档位与 0～4 台子机，写入后立即同步）
  * 锁定最大火力（每次刷新把当前火力写回 4.00P 并同步 4 台子机）
  * 读取/设置 残机（残り人数）与 符卡（スペルカード / 炸弹）
  * 无限残机 / 无限符卡：定时把对应字段写回 7
  * 读取/设置 分数（64 位）
  * 伤害倍率（0.10～100.00 倍，运行时只放大对敌伤害，不改分数/掉落）
  * 移速倍率（0.10～10.00 倍，只作用于自机移动，不影响子弹、敌人或道具）
  * 射速倍率（0.10～10.00 倍，同时加速主机与子机，不改变弹幕轨迹/伤害/得分）
  * 一键满状态、停止全部锁定

TH18（虹龙洞 ver 1.00a）、TH16（天空璋 ver 1.00a）、TH15（绀珠传 ver 1.00b）：
  * 读取/设置 火力（0～4.00P，同时控制子机数量）、残机、符卡
  * 锁定最大火力 / 无限残机 / 无限符卡；写入后立即刷新游戏内 HUD
  * 伤害倍率（0.10～100.00 倍）、移速倍率（0.10～10.00 倍）与射速倍率
    （0.10～10.00 倍），运行时内存代码补丁
  * 分数暂未适配，界面中禁用

TH17（鬼形兽）、TH14（辉针城 v1.00a）、TH13（神灵庙 v1.00c）、TH12、TH11、TH10：
  * 读取/设置 火力、残机、符卡（按各作内部单位）
  * 锁定最大火力 / 无限残机 / 无限符卡；写入后刷新游戏内 HUD
  * 伤害倍率（0.10～100.00 倍）与移速倍率（0.10～10.00 倍）；TH17 使用游戏
    原生倍率字段，其余作品为运行时内存代码补丁；射速倍率使用每帧一次的玩家射击
    排程包装器
  * 分数暂未适配，界面中禁用

TH08、TH07、TH06：
  * 早期浮点状态的数值写入与锁定（通过游戏原生函数或静态状态并重算完整性校验）
  * 伤害倍率（运行时调用点包装）、移速倍率（缩放玩家速度字段）与射速倍率
    （每帧重复调用玩家射击排程函数）
  * 分数暂未适配，界面中禁用

注意：
  * 界面右上角选择目标游戏；连接时按 exe 代码特征校验版本，不支持的版本会拒绝修改。
  * 界面语言支持简体中文、繁體中文、日本語、English、한국어，以及 العربية、
    Français、Deutsch、Español、Русский、Italiano、Bahasa Indonesia、Tiếng Việt、
    Português (Brasil)、ไทย、Polski、Nederlands、Türkçe；文本位于 locales/*.json，
    打包时随 exe 一起嵌入。
  * 界面不再提供 32P 解锁；火力始终限制在 0～4.00P，避免触发 4 格子机数组越界。
  * 伤害 / 移速 / 射速是运行时内存代码补丁，不写入磁盘文件；数值修改也只改内存。
  * HUD 与子机同步会临时在游戏内执行调用桩，调用完成即释放，不写任何文件。
  * 关闭游戏或关闭修改器后，内存数值类修改会失效。
"""
import ctypes
import ctypes.wintypes as wt
import os
import struct
import subprocess
import sys
import time
from datetime import datetime

import tkinter as tk
from tkinter import scrolledtext, messagebox

import i18n
from i18n import t

CREATE_NO_WINDOW = 0x08000000
PROCESS_NAME = 'th20.exe'

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
psapi = ctypes.WinDLL('psapi', use_last_error=True)

k32.OpenProcess.restype = wt.HANDLE
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.CloseHandle.argtypes = [wt.HANDLE]
k32.GetExitCodeProcess.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD)]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p,
                                  ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.WriteProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p,
                                   ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.VirtualProtectEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t,
                                 wt.DWORD, ctypes.POINTER(wt.DWORD)]
k32.VirtualQueryEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
k32.VirtualQueryEx.restype = ctypes.c_size_t
k32.VirtualAllocEx.restype = ctypes.c_void_p
k32.VirtualAllocEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t,
                               wt.DWORD, wt.DWORD]
k32.VirtualFreeEx.restype = wt.BOOL
k32.VirtualFreeEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD]
k32.FlushInstructionCache.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t]
k32.CreateRemoteThread.restype = wt.HANDLE
k32.CreateRemoteThread.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t,
                                   ctypes.c_void_p, ctypes.c_void_p, wt.DWORD,
                                   ctypes.POINTER(wt.DWORD)]
k32.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
k32.WaitForSingleObject.restype = wt.DWORD
k32.GetExitCodeThread.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD)]
k32.GetExitCodeThread.restype = wt.BOOL
psapi.EnumProcessModulesEx.argtypes = [ctypes.c_void_p, ctypes.POINTER(wt.HMODULE),
                                       wt.DWORD, ctypes.POINTER(wt.DWORD), wt.DWORD]
psapi.GetModuleBaseNameW.argtypes = [ctypes.c_void_p, wt.HMODULE, wt.LPWSTR, wt.DWORD]

# 原版 TH20 ver 1.00c 固定偏移（RVA = VA - 0x400000）
RVA_MGR = 0x1BA568                 # 全局管理器（玩家/状态数据）
RVA_ANCHOR = 0x4B7E20 - 0x400000   # 残机 getter 的代码字节，用来校验版本
ANCHOR_BYTES = bytes.fromhex('558bec83ec0c894dfcc745f807000000')
# TH20：按当前 power / power_per_level 重建主机与子机（官中称“灵力/异变槽”）动画。
# 等价于拾取火力道具后游戏自己调用的 PlayerInf::rebuild_option_animations(-1)。
RVA_OPTION_REBUILD = 0x4FACA0 - 0x400000

# 管理器对象内的指针
MGR_STATUS_PTR = 0x24
MGR_SCORE_MIRROR = 0x60            # 与 status+0x00 同步的 64 位分数

# status 对象内的偏移
OFF_SCORE = 0x00                   # int64
OFF_POWER = 0x30                   # int32，100 = 1.00P
OFF_MAXPOWER = 0x34
OFF_LIVES = 0xB8                   # 残机
OFF_MAXHEARTS = 0xBC
OFF_LIFEFRAG = 0xC0                # 残机碎片（かけら）0..3
OFF_BOMBS = 0xCC                   # 符卡 / 炸弹
OFF_BOMBFRAG = 0xD0                # 符卡碎片 0..3
OFF_MAXSTARS = 0xD8

# HUD（FrontInf）与其图标动画对象（sprite::Animation）。
RVA_HUD_CONTROLLER = 0x5C06A4 - 0x400000
HUD_LIFE_ANIMS = 0x50
HUD_BOMB_ANIMS = 0x6C
ANIM_INTERRUPT = 0x438            # set_animation_interrupt 写入的事件号
ANIM_POS = 0x5BC                  # vector_5bc.x，图标行水平位置
ANIM_CALLBACK = 0x568             # fields_550[6]；HUD 图标为 0

# 运行时 32P 解锁补丁（VA, 原字节, 补丁后字节）
PATCHES_32P = [
    (0x4993BC, '90010000', '800C0000'),
    (0x4B821C, '90010000', '800C0000'),
    (0x4BE0B5, '90010000', '800C0000'),
    (0x4BE155, '90010000', '800C0000'),
    (0x4BBDFE, '90010000', '800C0000'),
    (0x4B81C1, '5E8BE55DC3CCCCCCCCCCCCCCCCCCCC',
               '83F8047E05B8040000005E8BE55DC3'),
    (0x4ABF05, 'CC' * 43,
               '5589E55156894DFC8B4DFCE89BD4FEFF89C68B4DFCE8B1C2000089C189F099F7F95E89EC5DC3'),
    (0x4B5043, 'E858310000', 'E8BD6EFFFF'),
]

# 运行时伤害倍率补丁。
# 0x4C0480 = calculate_damage(...): 计算玩家子弹/炸弹对敌人的这一帧伤害并返回 int。
# 四个调用点都是 e8 rel32；把它们改到一张 RWX 页上的包装器，返回值再乘以倍率。
RVA_DAMAGE_CALC = 0x4C0480 - 0x400000
DAMAGE_CALL_SITES = (0x4A611E, 0x4A61E0, 0x4A63D8, 0x4A649A)
DAMAGE_PAGE_SIZE = 0x1000
DAMAGE_MULT_OFF = 0x40        # int32，倍率 × 1000
DAMAGE_RET_OFF = 0x44         # 包装器保存原调用返回地址
DAMAGE_CAP_STUB_OFF = 0x80     # TH08 等作品的伤害上限缩放桩
DAMAGE_MIN_MILLI = 100
DAMAGE_MAX_MILLI = 100000

# 运行时移速倍率补丁。
# 玩家正常移动的两条 mulss xmm0,[reg+0x20ec] 指令改成读取本页里的 float 倍率。
# 保留游戏原有的瞬时减速/加速字段，不改子弹、敌人、Hyper 或游戏 clock。
SPEED_PATCH_SITES = [
    (0x4FA4BB, bytes.fromhex('f30f5982ec200000')),
    (0x4FA4D2, bytes.fromhex('f30f5981ec200000')),
]
SPEED_PAGE_SIZE = 0x1000
SPEED_FACTOR_OFF = 0x00
SPEED_MIN = 0.10
SPEED_MAX = 10.00

# 运行时射速倍率：在“每帧一次的玩家射击排程函数”调用点写 E8 跳转到包装器。
# 包装器按累计倍率重复调用原排程函数，使主机与子机使用同一加速后的计时；
# 原版 SHT 的 fireInterval/fireFrame 判断仍然逐个虚拟帧执行，因此不会漏掉
# 任何弹幕行。页面内保存倍率、小数累加器、this/栈参数与重复次数。
FIRE_RATE_PAGE_SIZE = 0x1000
FIRE_RATE_MULT_OFF = 0x200
FIRE_RATE_ACC_OFF = 0x204
FIRE_RATE_THIS_OFF = 0x208
FIRE_RATE_ARG_OFF = 0x20C
FIRE_RATE_COUNT_OFF = 0x210
FIRE_RATE_RESULT_OFF = 0x214
FIRE_RATE_ENTRY_OFF = 0x218       # 诊断计数：排程入口被调用次数
FIRE_RATE_CALLS_OFF = 0x21C       # 诊断计数：原排程函数实际执行次数
FIRE_RATE_MIN = 0.10
FIRE_RATE_MAX = 10.00

MAX_POWER = 3200
ORIGINAL_MAX_POWER = 400
MAX_LIVES = 7
MAX_BOMBS = 7

# 多作品/版本档案。所有偏移都是相对模块基址的 RVA（VA - 0x400000）。
_ALL_PROFILES = [
    {
        'id': 'th20', 'display': 'TH20 锦上京', 'kind': 'th20',
        'exe': 'th20.exe',
        'fire_rate': {'tick_rva': 0x105A30, 'sites': (0x104300,),
                      'conv': 'ecx'},
        'anchor_rva': RVA_ANCHOR, 'anchor_bytes': ANCHOR_BYTES,
    },
    {
        'id': 'th18', 'display': 'TH18 虹龙洞', 'kind': 'legacy',
        'exe': 'th18.exe',
        'fire_rate': {'tick_rva': 0x5EA00, 'sites': (0x5C97C,),
                      'conv': 'ecx'},
        'anchor_rva': 0x5D1A3, 'anchor_bytes': bytes.fromhex(
            'a348cd4c00781dff3554cd4c008b0de0f24c00ff354ccd4c'),
        'power_rva': 0xCCD38, 'lives_rva': 0xCCD48, 'bombs_rva': 0xCCD58,
        'max_lives': 7, 'max_bombs': 7,
        # 按当前火力重建四台子机：Player::rebuild_options()
        # 该函数是 Player+0x620 的成员方法，栈上还要传入 Player* 本身。
        'power_sync': {'fn_rva': 0x5D5E0, 'ctrl_rva': 0xCF410,
                       'player_off': 0x620, 'push_player': True},
        'damage': {'fn_rva': 0x5F0F0,
                   'sites': (0x2EE75, 0x2F16E, 0x3955B, 0x3959D)},
        'speed_sites': [(0x5B5B6, bytes.fromhex('f30f1097ec770400'))],
        # TH18 的符卡图标不会随静态计数立刻重画；用游戏自己的 HUD 通知函数同步。
        # set_bombs(ecx=HUD控制器, count, fragments, max_stars)
        # 残机同理：set_lives(ecx=HUD控制器, count, fragments, max_hearts)
        'hud_controller_rva': 0xCF2E0,
        'hud_lives_fn_rva': 0x41F10,
        'hud_lives_frag_rva': 0xCCD4C,
        'hud_lives_max_rva': 0xCCD54,
        'hud_bombs_ctrl_rva': 0xCF2E0,
        'hud_bombs_fn_rva': 0x420E0,
        'hud_bombs_frag_rva': 0xCCD5C,
        'hud_bombs_max_rva': 0xCCD64,
    },
    {
        'id': 'th16', 'display': 'TH16 天空璋', 'kind': 'legacy',
        'exe': 'th16.exe',
        'fire_rate': {'tick_rva': 0x455D0, 'sites': (0x435AE,),
                      'conv': 'ecx'},
        'anchor_rva': 0x43D3A, 'anchor_bytes': bytes.fromhex(
            'a3f4574a00c70500584a000300000085c97418ff3504584a'),
        'power_rva': 0xA57E4, 'lives_rva': 0xA57F4, 'bombs_rva': 0xA5800,
        'max_lives': 8, 'max_bombs': 8,
        # 按当前火力重建子机：PlayerInner::repopulate_options()，PlayerInner = Player+0x610
        'power_sync': {'fn_rva': 0x440E0, 'ctrl_rva': 0xA6EF8, 'player_off': 0x610},
        'damage': {'fn_rva': 0x45A30,
                   'sites': (0x1C443, 0x1C5C5, 0x254CB, 0x2550D)},
        'speed_sites': [(0x41F43, bytes.fromhex('f30f109788660100'))],
        # TH16 的静态计数写入后，HUD 图标要调用游戏的刷新函数才会重画。
        # set_lives / set_bombs(ecx=HUD控制器, count, fragments)
        'hud_controller_rva': 0xA6DCC,
        'hud_lives_fn_rva': 0x2C280, 'hud_lives_frag_rva': 0xA57F8,
        'hud_bombs_fn_rva': 0x2C390, 'hud_bombs_frag_rva': 0xA5804,
    },
    {
        'id': 'th15', 'display': 'TH15 绀珠传', 'kind': 'legacy',
        'exe': 'th15.exe',
        'fire_rate': {'tick_rva': 0x58DE0, 'sites': (0x557F5,),
                      'conv': 'ecx'},
        'anchor_rva': 0x56398, 'anchor_bytes': bytes.fromhex(
            'a350744e007812ff3554744e008b0d8c9a4e0050e89f44fe'),
        'power_rva': 0xE7440, 'lives_rva': 0xE7450, 'bombs_rva': 0xE745C,
        'max_lives': 8, 'max_bombs': 8,
        # 按当前火力重建子机：Player::configure_options()
        'power_sync': {'fn_rva': 0x567B0, 'ctrl_rva': 0xE9BB8, 'player_off': 0},
        'damage': {'fn_rva': 0x594E0,
                   'sites': (0x27B20, 0x27BC8, 0x31B0B, 0x31B4D)},
        'speed_sites': [(0x543EC, bytes.fromhex('f30f1097d0620100'))],
        # TH15 的 HUD 图标只有在游戏的换命/放符卡通知函数被调用时才刷新；
        # 直接写静态数值后调用这两个函数，可让图标立即与数值一致。
        'hud_controller_rva': 0xE9A8C,
        'hud_lives_fn_rva': 0x3A850, 'hud_lives_frag_rva': 0xE7454,
        'hud_bombs_fn_rva': 0x3A960, 'hud_bombs_frag_rva': 0xE7460,
    },
    {
        'id': 'th17', 'display': 'TH17 鬼形兽', 'kind': 'th17',
        'exe': 'th17.exe',
        'fire_rate': {'tick_rva': 0x4A8D0, 'sites': (0x48A96,),
                      'conv': 'ecx'},
        'anchor_rva': 0x2FC60, 'anchor_bytes': bytes.fromhex(
            '558bec83ec088bd1837a5400568d72548955f80f84c80000'),
        'max_lives': 8, 'max_bombs': 8, 'max_power': 400,
        'max_power_addr': 0x4B5A34,
        'fields': {
            'power': {'addr': 0x4B5A30, 'fmt': '<i'},
            'lives': {'addr': 0x4B5A40, 'fmt': '<i'},
            'bombs': {'addr': 0x4B5A4C, 'fmt': '<i'},
        },
        'has_bombs': True,
        # thiscall：ecx=HUD 对象指针，栈参数 (count, fragments)
        'hud': {
            'lives': {'mode': 'thiscall', 'fn': 0x42FC60, 'ptr': 0x4B76AC,
                      'frag': 0x4B5A44},
            'bombs': {'mode': 'thiscall', 'fn': 0x42FD50, 'ptr': 0x4B76AC,
                      'frag': 0x4B5A50},
        },
        # 游戏自带玩家倍率字段（ECLplus 资料确认）：Player* 来自 0x4B77D0。
        'native_multipliers': {
            'ptr': 0x4B77D0,
            'damage_off': 0x1907C,
            'speed_off': 0x18EC8,
            'fmt': '<f',
        },
    },
    {
        'id': 'th14', 'display': 'TH14 辉针城', 'kind': 'th14',
        'exe': 'th14.exe',
        'fire_rate': {'tick_rva': 0x50FB0, 'sites': (0x4EA46,),
                      'conv': 'ecx'},
        'anchor_rva': 0x34EF0, 'anchor_bytes': bytes.fromhex(
            '558bec83ec088bc157837858008d78588945fc0f84be0000'),
        'max_lives': 8, 'max_bombs': 8, 'max_power': 400,
        'max_power_addr': 0x4F783C,
        'fields': {
            'power': {'addr': 0x4F7838, 'fmt': '<i'},
            'lives': {'addr': 0x4F7844, 'fmt': '<i'},
            'bombs': {'addr': 0x4F7850, 'fmt': '<i'},
        },
        'has_bombs': True,
        'hud': {
            'lives': {'mode': 'thiscall', 'fn': 0x434EF0, 'ptr': 0x4DD530,
                      'frag': 0x4F7848},
            'bombs': {'mode': 'thiscall', 'fn': 0x434FD0, 'ptr': 0x4DD530,
                      'frag': 0x4F7854},
        },
        # 玩家伤害汇总函数（0x451430），以整数 EAX 返回。
        'damage': {'fn_rva': 0x51430,
                   'sites': (0x239D7, 0x23A7F, 0x2CA7C, 0x2CABF)},
        # PLAYER_PTR（0x4DD65C，v1.00a）；+0x5F4 起四个定点移速 int。
        'speed_fields': {
            'ptr': 0x4DD65C,
            'offsets': (0x5F4, 0x5F8, 0x5FC, 0x600),
            'fmt': '<i',
        },
    },
    {
        'id': 'th13', 'display': 'TH13 神灵庙', 'kind': 'th13',
        'exe': 'th13.exe',
        'fire_rate': {'tick_rva': 0x460D0, 'sites': (0x43BFF,),
                      'conv': 'eax'},
        'anchor_rva': 0x2AE90, 'anchor_bytes': bytes.fromhex(
            '558bec51538b5d0883c358833b000f84b30000008b4d0c5657'),
        'max_lives': 8, 'max_bombs': 8, 'max_power': 400,
        'max_power_addr': 0x4BE7EC,
        'fields': {
            'power': {'addr': 0x4BE7E8, 'fmt': '<i'},
            'lives': {'addr': 0x4BE7F4, 'fmt': '<i'},
            'bombs': {'addr': 0x4BE800, 'fmt': '<i'},
        },
        'has_bombs': True,
        'hud': {
            'lives': {'mode': 'stdcall', 'fn': 0x42AE90, 'ptr': 0x4C2190,
                      'frag': 0x4BE7F8},
            'bombs': {'mode': 'stdcall', 'fn': 0x42AF60, 'ptr': 0x4C2190,
                      'frag': 0x4BE804},
        },
        # 玩家伤害汇总函数（0x446870），以整数 EAX 返回（上限 80）。
        'damage': {'fn_rva': 0x46870, 'sites': (0x19B59, 0x19BC9, 0x22D31)},
        # PLAYER_PTR（0x4C22C4）指向玩家对象；+0x5CC 起四个定点移速 int。
        'speed_fields': {
            'ptr': 0x4C22C4,
            'offsets': (0x5CC, 0x5D0, 0x5D4, 0x5D8),
            'fmt': '<i',
        },
    },
    {
        'id': 'th12', 'display': 'TH12 星莲船', 'kind': 'th12',
        'exe': 'th12.exe',
        'fire_rate': {'tick_rva': 0x39A40, 'sites': (0x3755A,),
                      'conv': 'stack', 'ret_bytes': 4},
        'anchor_rva': 0x1CE60, 'anchor_bytes': bytes.fromhex(
            '53558b6c2410565733ff85ed7e418b74241481c6a4040000'),
        'max_lives': 8, 'max_bombs': 8, 'max_power': 128,
        'fields': {
            'power': {'addr': 0x4B0C48, 'fmt': '<i'},
            'lives': {'addr': 0x4B0C98, 'fmt': '<i'},
            'bombs': {'addr': 0x4B0CA0, 'fmt': '<i'},
        },
        'has_bombs': True,
        'hud': {
            'lives': {'mode': 'stdcall', 'fn': 0x41CE60, 'ptr': 0x4B43E4,
                      'frag': 0x4B0C9C},
            'bombs': {'mode': 'stdcall', 'fn': 0x41CF40, 'ptr': 0x4B43E4,
                      'frag': 0x4B0CA4},
        },
        # 玩家伤害函数 ComputeSecondaryDamage（0x439ED0）的直接调用与环形宿主
        # 结果都汇合到 0x413D90；在此乘倍率，避开 30/70/80 曲线上限。
        'damage': {
            'fn_rva': 0x39ED0,
            'return_hook': {
                'rva': 0x13D90, 'resume_rva': 0x13D96,
                'bytes': bytes.fromhex('8b0d14454b00'),
                'post': bytes.fromhex('8b0d14454b00'),
            },
        },
        # 玩家对象 g_SecondaryActorReferences 内的四个移速档位。
        'speed_fields': {
            'ptr': 0x4B4514,
            'offsets': (0x990, 0x994, 0x998, 0x99C),
            'fmt': '<i',
        },
    },
    {
        'id': 'th11', 'display': 'TH11 地灵殿', 'kind': 'th11',
        'exe': 'th11.exe',
        'fire_rate': {'tick_rva': 0x34380, 'sites': (0x31B15,),
                      'conv': 'eax'},
        'anchor_rva': 0x1A060, 'anchor_bytes': bytes.fromhex(
            '33c985d27e3a53568d87140400008bf28bcaeb0c8da42400'),
        # 本作没有独立炸弹数：使用符卡/远隔灵击会消耗 1.00 Power。
        'max_lives': 9, 'max_bombs': 0, 'max_power': 80,
        # 实际上限由游戏按装备设置写入此全局（demo 中读到 80，unit=20）。
        'max_power_addr': 0x4A5748,
        'fields': {
            'power': {'addr': 0x4A56E8, 'fmt': '<i'},
            'lives': {'addr': 0x4A5718, 'fmt': '<i'},
        },
        'has_bombs': False,
        'hud': {
            'lives': {'mode': 'edi_edx', 'fn': 0x41A060, 'ptr': 0x4A8D84,
                      'frag': 0x4A571C},
        },
        # 直接采样与弧形宿主的结果汇合到 0x411BD4；在读取全局前乘倍率，
        # 避开弧形路径的 30/70/80 曲线上限。
        'damage': {
            'fn_rva': 0x347F0,
            'return_hook': {
                'rva': 0x11BD6, 'resume_rva': 0x11BDB,
                'bytes': bytes.fromhex('a1b48e4a00'),
                'post': bytes.fromhex('89c6a1b48e4a00'),
            },
        },
        # 玩家控制器实例内的四个移速档位（int）。
        'speed_fields': {
            'ptr': 0x4A8EB4,
            'offsets': (0x890, 0x894, 0x898, 0x89C),
            'fmt': '<i',
        },
    },
    {
        'id': 'th10', 'display': 'TH10 风神录', 'kind': 'th10',
        'exe': 'th10.exe',
        'fire_rate': {'tick_rva': 0x281D0, 'sites': (0x262C7,),
                      'conv': 'eax'},
        'anchor_rva': 0x13790, 'anchor_bytes': bytes.fromhex(
            '33d285c9578bf87e1c568d87dc4c00008bf18bd183080205'),
        # 本作没有独立炸弹数：使用符卡会消耗 1.00 Power。
        'max_lives': 9, 'max_bombs': 0, 'max_power': 128,
        'fields': {
            'power': {'addr': 0x474C48, 'fmt': '<h'},
            'lives': {'addr': 0x474C70, 'fmt': '<i'},
        },
        'has_bombs': False,
        'hud': {
            'lives': {'mode': 'eax_ecx', 'fn': 0x413790, 'ptr': 0x47770C},
        },
        # 伤害函数 Player::CalculateDamageToTarget（0x428630）的唯一调用点。
        'damage': {'fn_rva': 0x28630, 'sites': (0xE13C,)},
        # 移速：g_Player 指向的 Player 对象内四个速度档位（int，像素/帧×100）。
        'speed_fields': {
            'ptr': 0x477834,
            'offsets': (0x3D4, 0x3D8, 0x3DC, 0x3E0),
            'fmt': '<i',
        },
    },
    {
        'id': 'th06', 'display': 'TH06 红魔乡', 'kind': 'th06',
        # 本机为日文原版 exe（ver 1.02h），文件名不是 th06.exe。
        'exe': '東方紅魔郷.exe',
        'fire_rate': {'tick_rva': 0x29710, 'sites': (0x29199,),
                      'conv': 'stack', 'ret_bytes': 0},
        'anchor_rva': 0x27770, 'anchor_bytes': bytes.fromhex(
            '558bec83ec10894df0c7058c5f5a000000000068ff4040ff'),
        'max_lives': 8, 'max_bombs': 8, 'max_power': 128,
        # g_GameManager 是对象本体（不是指针）；数值为 u16 火力、i8 残机/炸弹，无完整性校验。
        'state_obj': 0x69BCA0, 'state_direct': True,
        'power_off': 0x1810, 'lives_off': 0x181A, 'bombs_off': 0x181B,
        'field_formats': {'power': '<H', 'lives': '<b', 'bombs': '<b'},
        'direct_mode': True,
        # g_Gui.flags 位于对象起始处：flag0 残机 / flag1 炸弹 / flag2 火力（各 2 位）。
        'gui_obj': 0x69BC30, 'gui_flags_off': 0,
        # 玩家伤害函数 CalcDamageToEnemy（0x4264B0）的唯一调用点。
        # EnemyManager 随后把 damage 硬截到 70；倍率 >1 时需同步缩放上限。
        'damage': {
            'fn_rva': 0x264B0, 'sites': (0x127D0,),
            'cap_rva': 0x127D8, 'cap_resume_rva': 0x127E5,
            'cap_bytes': bytes.fromhex('837df8467c07c745f846000000'),
            'cap_base': 70, 'cap_local_off': -8,
        },
        # g_Player 是对象本体（0x6CA628），characterData 起四个 float 移速。
        'speed_fields': {
            'base': 0x6CA628,
            'offsets': (0x9F4, 0x9F8, 0x9FC, 0xA00),
            'fmt': '<f',
        },
    },
    {
        'id': 'th07', 'display': 'TH07 妖妖梦', 'kind': 'th07',
        'exe': 'th07.exe',
        'fire_rate': {'tick_rva': 0x3D880, 'sites': (0x42091,),
                      'conv': 'ecx'},
        'anchor_rva': 0x2D5CD, 'anchor_bytes': bytes.fromhex(
            '558bec5157894dfc8b4dfce8037afdff85c0740fb9b400000083c8ffbf505957'),
        'max_lives': 8, 'max_bombs': 8, 'max_power': 128,
        'state_obj': 0x626270, 'state_inner_ptr': 8,
        'power_off': 0x7C, 'lives_off': 0x5C, 'bombs_off': 0x68,
        # 原生 Add 函数先校验完整性，再增减并重算校验和（不会触发反篡改退出）。
        'add_mode': True,
        'add_power_rva': 0x325E0, 'add_lives_rva': 0x2D5CD, 'add_bombs_rva': 0x2D612,
        'gui_obj': 0x49FBF0, 'gui_flags_off': 4,
        # 玩家伤害函数 CalcDamageToEnemy（0x43D9E0）的两处调用。
        # EnemyManager 随后把 damage 硬截到 70；倍率 >1 时需同步缩放上限。
        'damage': {
            'fn_rva': 0x3D9E0, 'sites': (0x2112F, 0x2116A),
            'cap_rva': 0x21332, 'cap_resume_rva': 0x2133F,
            'cap_bytes': bytes.fromhex('837de8467c07c745e846000000'),
            'cap_base': 70, 'cap_local_off': -0x18,
        },
        # g_Player（0x4BDAD8）内的 shooterData 指针字段，ShtData+0x24 起四个速度 float。
        'speed_fields': {
            'ptr_chains': ({'base': 0x4BDAD8, 'off': 0xB7E70},),
            'offsets': (0x24, 0x28, 0x2C, 0x30),
            'fmt': '<f',
        },
    },
    {
        'id': 'th08', 'display': 'TH08 永夜抄', 'kind': 'th08',
        'exe': 'th08.exe',
        'fire_rate': {'tick_rva': 0x51500, 'sites': (0x4C4ED,),
                      'conv': 'ecx'},
        'anchor_rva': 0x2F2B0, 'anchor_bytes': bytes.fromhex(
            '558bec51894dfc8b45fc8b4808d94174e8ab4b07'),
        'max_lives': 8, 'max_bombs': 8, 'max_power': 128,
        'state_obj': 0x160F508, 'state_inner_ptr': 8,
        'power_off': 0x98, 'lives_off': 0x74, 'bombs_off': 0x80,
        # 游戏原生 setter：写 float 后同步重算反篡改校验和（直接写字段会被判定篡改）。
        'set_power_rva': 0x6FA0, 'set_lives_rva': 0x6E20, 'set_bombs_rva': 0x6F30,
        # g_Gui：flags 在 +4，位域 life(bit0-1)/bomb(bit2-3)/power(bit4-5)；
        # 置 2 会让游戏在接下来的帧重画 HUD 星标和火力文字。
        'gui_obj': 0x160F428, 'gui_flags_off': 4,
        # 玩家伤害函数 CalcDamageToEnemy（0x451670）的三处调用。
        # EnemyManagerUpdate 随后把 damage 硬截到 70，因此倍率 >1 时必须同步
        # 缩放这个上限，否则提升会被截断。上限处原文为 13 字节。
        'damage': {
            'fn_rva': 0x51670, 'sites': (0x2C773, 0x2D0DA, 0x2D127),
            'cap_rva': 0x2D23E, 'cap_resume_rva': 0x2D24B,
            'cap_bytes': bytes.fromhex('837de8467c07c745e846000000'),
            'cap_base': 70, 'cap_local_off': -0x18,
        },
        # g_Player（0x17D5EF8）的 primary/secondary ShtFile 指针；原始 SHT 内四个速度 float。
        'speed_fields': {
            'ptr_chains': (
                {'base': 0x17D5EF8, 'off': 0xE2A74},
                {'base': 0x17D5EF8, 'off': 0xE2A78},
            ),
            'offsets': (0x24, 0x28, 0x2C, 0x30),
            'fmt': '<f',
        },
    },
]
# 目标游戏按版本号从高到低排列：TH20 → TH18 → TH17 → TH16 → … → TH06。
_ALL_PROFILES.sort(key=lambda p: int(p['id'][2:]), reverse=True)
# 尚未完成实机验证的档案保留在源码中，但不出现在选择列表里。
PROFILES = [p for p in _ALL_PROFILES if p.get('enabled', True)]
PROFILE_BY_LABEL = {p['display']: p for p in PROFILES}


def refresh_profile_display_names():
    """按当前界面语言更新作品显示名与下拉框查找表。"""
    for p in _ALL_PROFILES:
        name = t('game.' + p['id'])
        if name and name != 'game.' + p['id']:
            p['display'] = name
    PROFILE_BY_LABEL.clear()
    PROFILE_BY_LABEL.update({p['display']: p for p in PROFILES})


class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p),
                ('AllocationBase', ctypes.c_void_p),
                ('AllocationProtect', wt.DWORD),
                ('PartitionId', wt.WORD),
                ('RegionSize', ctypes.c_size_t),
                ('State', wt.DWORD),
                ('Protect', wt.DWORD),
                ('Type', wt.DWORD)]


def find_game_pid(process_name=PROCESS_NAME):
    try:
        out = subprocess.check_output(
            ['tasklist', '/fi', 'imagename eq ' + process_name, '/fo', 'csv', '/nh'],
            creationflags=CREATE_NO_WINDOW,
        ).decode('gbk', 'ignore')
    except Exception:
        return None
    for line in out.splitlines():
        line = line.strip()
        if line.startswith('"'):
            try:
                return int(line.split(',')[1].strip('"'))
            except Exception:
                pass
    return None


def build_damage_wrapper(page, base, calc_rva=RVA_DAMAGE_CALC):
    """返回 32 位 x86 包装器：调用原 damage 函数，再把 EAX 返回值按倍率缩放。"""
    mult = page + DAMAGE_MULT_OFF
    ret_slot = page + DAMAGE_RET_OFF
    target = base + calc_rva
    cont = page + 16
    code = bytearray()
    # pop dword ptr [ret_slot]：保存调用者返回地址；此时栈顶正好是原函数的第一个参数
    code += b'\x8f\x05' + struct.pack('<I', ret_slot)
    # push cont：作为原函数的返回地址
    code += b'\x68' + struct.pack('<I', cont)
    # jmp target：原函数的约定不变（ECX=this，栈参数在 [esp+4]）
    code += b'\xe9' + struct.pack('<i', target - (page + 16))
    if len(code) != 16:
        raise RuntimeError(t('error.wrapper_offset'))
    # cont: imul dword ptr [mult] ; mov ecx,1000 ; idiv ecx ; jmp [ret_slot]
    code += b'\xf7\x2d' + struct.pack('<I', mult)
    code += b'\xb9\xe8\x03\x00\x00'
    code += b'\xf7\xf9'
    code += b'\xff\x25' + struct.pack('<I', ret_slot)
    return bytes(code)


def build_damage_cap_stub(stub_addr, mult_addr, resume_addr, base_cap, local_off):
    """缩放调用方硬编码伤害上限的包装桩（TH08 的 EnemyManager 用 70 上限）。

    原逻辑是 ``if (damage >= 70) damage = 70;``。这里用同一倍率把 70 变为
    ``70 * factor``，并在跳回原代码前恢复所有寄存器与标志。
    """
    if not -128 <= local_off <= 127:
        raise ValueError('damage cap local offset out of range')
    code = bytearray()
    code += b'\x9c\x60'                              # pushfd ; pushad
    code += b'\xb8' + struct.pack('<i', int(base_cap))  # mov eax, cap
    code += b'\xf7\x2d' + struct.pack('<I', mult_addr)  # imul eax, [factor]
    code += b'\xb9\xe8\x03\x00\x00'                   # mov ecx, 1000
    code += b'\x99'                                   # cdq
    code += b'\xf7\xf9'                               # idiv ecx
    code += b'\x39\x45' + struct.pack('<b', local_off)  # cmp [ebp+local], eax
    code += b'\x7c\x03'                               # jl skip
    code += b'\x89\x45' + struct.pack('<b', local_off)  # mov [ebp+local], eax
    code += b'\x61\x9d'                               # popad ; popfd
    code += b'\xe9' + struct.pack('<i', resume_addr - (stub_addr + len(code) + 5))
    return bytes(code)


def build_damage_return_stub(stub_addr, mult_addr, resume_addr, post=b''):
    """在最终伤害值写出之前乘倍率，供 TH11/TH12 的汇合点钩子使用。

    与 build_damage_wrapper 不同，这个桩作用于调用方已经汇总/曲线处理后的
    EAX，因此不会被各作原本的 30/70/80 上限截断；``post`` 是原位置被覆盖
    指令以及必要的赋值（例如 mov esi, eax）。
    """
    code = bytearray()
    code += b'\x9c'                                   # pushfd
    code += b'\x51\x52'                               # push ecx ; push edx
    code += b'\x8b\x0d' + struct.pack('<I', mult_addr)  # mov ecx, [factor]
    code += b'\x0f\xaf\xc1'                           # imul eax, ecx
    code += b'\xb9\xe8\x03\x00\x00'                   # mov ecx, 1000
    code += b'\x99'                                   # cdq
    code += b'\xf7\xf9'                               # idiv ecx
    code += b'\x5a\x59\x9d'                           # pop edx ; pop ecx ; popfd
    code += post
    code += b'\xe9' + struct.pack('<i', resume_addr - (stub_addr + len(code) + 5))
    return bytes(code)


def build_fire_rate_wrapper(page, target, conv, ret_bytes=0):
    """包装 Player 射击排程函数：按累计倍率在一次真实帧内调用原函数多次。

    原函数的调用约定由 ``conv`` 指定：``ecx`` / ``eax`` 为 this 指针寄存器，
    ``stack`` 为唯一栈参数（TH06 cdecl / TH12 stdcall）。重复调用时每个虚拟帧
    都完整执行原函数，因此 SHT 的间隔/相位判断与主机、子机计时都保持原样。
    """
    if conv not in ('ecx', 'eax', 'stack'):
        raise ValueError('unsupported fire-rate calling convention')
    if conv == 'stack' and ret_bytes not in (0, 4):
        raise ValueError('unsupported fire-rate stack cleanup')

    code = bytearray()

    def emit(data):
        code.extend(data)

    def abs32(addr):
        return struct.pack('<I', addr)

    # 保存原始 EAX，作为本帧重复次数为 0 时的返回值。
    emit(b'\xa3' + abs32(page + FIRE_RATE_RESULT_OFF))
    emit(b'\xff\x05' + abs32(page + FIRE_RATE_ENTRY_OFF))
    if conv == 'ecx':
        emit(b'\x89\x0d' + abs32(page + FIRE_RATE_THIS_OFF))
    elif conv == 'eax':
        emit(b'\xa3' + abs32(page + FIRE_RATE_THIS_OFF))
    else:
        # call 进入包装器时栈为 [返回地址, this]，与调用原函数时完全相同。
        emit(b'\x8b\x44\x24\x04')                 # mov eax, [esp+4]
        emit(b'\xa3' + abs32(page + FIRE_RATE_ARG_OFF))

    emit(b'\xa1' + abs32(page + FIRE_RATE_MULT_OFF))   # eax = factor_milli
    emit(b'\x01\x05' + abs32(page + FIRE_RATE_ACC_OFF))  # acc += factor
    emit(b'\xa1' + abs32(page + FIRE_RATE_ACC_OFF))
    emit(b'\x31\xd2')                                  # xor edx, edx
    emit(b'\xb9\xe8\x03\x00\x00')                      # mov ecx, 1000
    emit(b'\xf7\xf1')                                  # div ecx
    emit(b'\x89\x15' + abs32(page + FIRE_RATE_ACC_OFF))  # acc = remainder
    emit(b'\xa3' + abs32(page + FIRE_RATE_COUNT_OFF))  # count = quotient
    emit(b'\x85\xc0')                                  # test eax, eax
    jz_pos = len(code)
    emit(b'\x74\x00')
    loop_start = len(code)
    if conv == 'ecx':
        emit(b'\x8b\x0d' + abs32(page + FIRE_RATE_THIS_OFF))
    elif conv == 'eax':
        emit(b'\xa1' + abs32(page + FIRE_RATE_THIS_OFF))
    else:
        emit(b'\xff\x35' + abs32(page + FIRE_RATE_ARG_OFF))  # push [arg]
    call_pos = len(code)
    emit(b'\xe8\x00\x00\x00\x00')
    code[call_pos + 1:call_pos + 5] = struct.pack(
        '<i', target - (page + call_pos + 5))
    emit(b'\xff\x05' + abs32(page + FIRE_RATE_CALLS_OFF))
    if conv == 'stack' and ret_bytes == 0:
        emit(b'\x83\xc4\x04')                           # add esp, 4
    emit(b'\xa3' + abs32(page + FIRE_RATE_RESULT_OFF))
    emit(b'\xff\x0d' + abs32(page + FIRE_RATE_COUNT_OFF))
    jnz_pos = len(code)
    emit(b'\x75\x00')
    done_pos = len(code)
    emit(b'\xa1' + abs32(page + FIRE_RATE_RESULT_OFF))
    emit(b'\xc3' if ret_bytes == 0 else b'\xc2\x04\x00')

    jz_delta = done_pos - (jz_pos + 2)
    jnz_delta = loop_start - (jnz_pos + 2)
    if not (-128 <= jz_delta <= 127 and -128 <= jnz_delta <= 127):
        raise RuntimeError('fire-rate wrapper branch out of range')
    code[jz_pos + 1] = jz_delta & 0xFF
    code[jnz_pos + 1] = jnz_delta & 0xFF
    return bytes(code)


class GameMemory:
    """对运行中的 th20.exe 的读写封装。"""

    def __init__(self, pid, process_name=PROCESS_NAME,
                 anchor_rva=RVA_ANCHOR, anchor_bytes=ANCHOR_BYTES):
        self.pid = pid
        self.process_name = process_name
        self.h = k32.OpenProcess(0x1F0FFF, False, pid)
        if not self.h:
            raise RuntimeError(t('error.open_process', err=ctypes.get_last_error()))
        mods = (wt.HMODULE * 1024)()
        needed = wt.DWORD()
        if not psapi.EnumProcessModulesEx(ctypes.c_void_p(self.h), mods,
                                          ctypes.sizeof(mods), ctypes.byref(needed), 0x03):
            k32.CloseHandle(self.h)
            raise RuntimeError(t('error.enum_modules'))
        buf = ctypes.create_unicode_buffer(260)
        self.base = None
        for i in range(needed.value // ctypes.sizeof(wt.HMODULE)):
            if psapi.GetModuleBaseNameW(ctypes.c_void_p(self.h), mods[i], buf, 260):
                if buf.value.lower() == process_name.lower():
                    self.base = mods[i]
                    break
        if not self.base:
            k32.CloseHandle(self.h)
            raise RuntimeError(t('error.module_not_found', name=process_name))
        try:
            anchor = self.read(self.base + anchor_rva, len(anchor_bytes))
        except Exception:
            k32.CloseHandle(self.h)
            raise RuntimeError(t('error.read_code'))
        if anchor != anchor_bytes:
            k32.CloseHandle(self.h)
            raise RuntimeError(t('error.unsupported_version', exe=process_name))

    def alive(self):
        code = wt.DWORD()
        if not k32.GetExitCodeProcess(self.h, ctypes.byref(code)):
            return False
        return code.value == 259  # STILL_ACTIVE

    def close(self):
        try:
            k32.CloseHandle(self.h)
        except Exception:
            pass

    def read(self, addr, n):
        b = ctypes.create_string_buffer(n)
        got = ctypes.c_size_t()
        if not k32.ReadProcessMemory(self.h, ctypes.c_void_p(addr), b, n, ctypes.byref(got)) \
                or got.value != n:
            raise OSError(t('error.read_memory', addr='%#x' % addr))
        return b.raw

    def try_read(self, addr, n):
        b = ctypes.create_string_buffer(n)
        got = ctypes.c_size_t()
        ok = k32.ReadProcessMemory(self.h, ctypes.c_void_p(addr), b, n, ctypes.byref(got))
        return b.raw[:got.value] if ok else None

    def write(self, addr, data):
        old = wt.DWORD()
        k32.VirtualProtectEx(self.h, ctypes.c_void_p(addr), len(data), 0x40, ctypes.byref(old))
        got = ctypes.c_size_t()
        # create_string_buffer 不接受 bytearray（只接受 bytes 等只读缓冲），
        # 调用桩用 bytearray 拼接时先统一转换。
        b = ctypes.create_string_buffer(bytes(data), len(data))
        ok = k32.WriteProcessMemory(self.h, ctypes.c_void_p(addr), b, len(data), ctypes.byref(got))
        k32.VirtualProtectEx(self.h, ctypes.c_void_p(addr), len(data), old.value, ctypes.byref(old))
        if not ok or got.value != len(data):
            raise OSError(t('error.write_memory', addr='%#x' % addr))

    def r32(self, addr):
        return struct.unpack('<I', self.read(addr, 4))[0]

    def ri32(self, addr):
        return struct.unpack('<i', self.read(addr, 4))[0]

    def w32(self, addr, value):
        self.write(addr, struct.pack('<i', value))

    def w64(self, addr, value):
        self.write(addr, struct.pack('<Q', value))

    def call_function(self, fn, ecx=0, args=()):
        """在本进程里执行一段 Thiscall 调用桩（ecx=对象指针，栈上传参数）。

        用于调用游戏自己的 HUD 刷新、子机重建等函数。临时页在调用返回后释放；
        若等待超时则保留页面，避免在线程仍可能执行时释放。
        """
        page = None
        thread = None
        try:
            page = k32.VirtualAllocEx(self.h, None, 0x1000, 0x3000, 0x40)
            if not page:
                raise OSError(t('error.virtual_alloc'))
            stub = bytearray(b'\xb9' + struct.pack('<I', ecx & 0xFFFFFFFF))
            for arg in reversed(args):
                stub += b'\x68' + struct.pack('<I', int(arg) & 0xFFFFFFFF)
            stub += (b'\xb8' + struct.pack('<I', fn & 0xFFFFFFFF) +
                     b'\xff\xd0' +       # call eax
                     b'\x31\xc0' +       # xor eax,eax
                     b'\xc2\x04\x00')    # ret 4（清理线程入口参数）
            self.write(page, bytes(stub))
            k32.FlushInstructionCache(self.h, ctypes.c_void_p(page), len(stub))
            tid = wt.DWORD()
            thread = k32.CreateRemoteThread(
                self.h, None, 0, ctypes.c_void_p(page), None, 0,
                ctypes.byref(tid))
            if not thread:
                raise OSError(t('error.create_remote_thread'))
            waited = k32.WaitForSingleObject(thread, 1000)
            if waited == 0:
                k32.CloseHandle(thread)
                thread = None
                k32.VirtualFreeEx(self.h, ctypes.c_void_p(page), 0, 0x8000)
                page = None
                return True
            return False
        finally:
            if thread:
                try:
                    k32.CloseHandle(thread)
                except Exception:
                    pass

    def call_function_eax_ecx(self, fn, eax=0, ecx=0):
        """调用约定为 eax=对象指针、ecx=参数 的函数（TH10 HUD 通知使用）。"""
        page = None
        thread = None
        try:
            page = k32.VirtualAllocEx(self.h, None, 0x1000, 0x3000, 0x40)
            if not page:
                raise OSError(t('error.virtual_alloc'))
            stub = (b'\xba' + struct.pack('<I', fn & 0xFFFFFFFF) +  # mov edx, fn
                    b'\xb8' + struct.pack('<I', eax & 0xFFFFFFFF) +  # mov eax, obj
                    b'\xb9' + struct.pack('<I', ecx & 0xFFFFFFFF) +  # mov ecx, arg
                    b'\xff\xd2' +       # call edx
                    b'\x31\xc0' +       # xor eax,eax
                    b'\xc2\x04\x00')    # ret 4
            self.write(page, bytes(stub))
            k32.FlushInstructionCache(self.h, ctypes.c_void_p(page), len(stub))
            tid = wt.DWORD()
            thread = k32.CreateRemoteThread(
                self.h, None, 0, ctypes.c_void_p(page), None, 0,
                ctypes.byref(tid))
            if not thread:
                raise OSError(t('error.create_remote_thread'))
            waited = k32.WaitForSingleObject(thread, 1000)
            if waited == 0:
                k32.CloseHandle(thread)
                thread = None
                k32.VirtualFreeEx(self.h, ctypes.c_void_p(page), 0, 0x8000)
                page = None
                return True
            return False
        finally:
            if thread:
                try:
                    k32.CloseHandle(thread)
                except Exception:
                    pass

    def call_function_edi_edx(self, fn, edi=0, edx=0, stack_args=()):
        """调用约定为 edi=指针、edx=计数、其余参数在栈上的函数（TH11 HUD）。"""
        page = None
        thread = None
        try:
            page = k32.VirtualAllocEx(self.h, None, 0x1000, 0x3000, 0x40)
            if not page:
                raise OSError(t('error.virtual_alloc'))
            stub = (b'\xbf' + struct.pack('<I', edi & 0xFFFFFFFF) +  # mov edi, ptr
                    b'\xba' + struct.pack('<I', edx & 0xFFFFFFFF))   # mov edx, count
            for arg in reversed(stack_args):
                stub += b'\x68' + struct.pack('<I', int(arg) & 0xFFFFFFFF)
            stub += (b'\xb8' + struct.pack('<I', fn & 0xFFFFFFFF) +
                     b'\xff\xd0' +       # call eax
                     b'\x31\xc0' +       # xor eax,eax
                     b'\xc2\x04\x00')    # ret 4
            self.write(page, bytes(stub))
            k32.FlushInstructionCache(self.h, ctypes.c_void_p(page), len(stub))
            tid = wt.DWORD()
            thread = k32.CreateRemoteThread(
                self.h, None, 0, ctypes.c_void_p(page), None, 0,
                ctypes.byref(tid))
            if not thread:
                raise OSError(t('error.create_remote_thread'))
            waited = k32.WaitForSingleObject(thread, 1000)
            if waited == 0:
                k32.CloseHandle(thread)
                thread = None
                k32.VirtualFreeEx(self.h, ctypes.c_void_p(page), 0, 0x8000)
                page = None
                return True
            return False
        finally:
            if thread:
                try:
                    k32.CloseHandle(thread)
                except Exception:
                    pass

    def regions(self, writable=False):
        out = []
        addr = 0
        while addr < 0x7FFFFFFF:
            mbi = MBI()
            if not k32.VirtualQueryEx(self.h, ctypes.c_void_p(addr), ctypes.byref(mbi),
                                      ctypes.sizeof(mbi)):
                break
            if mbi.State == 0x1000 and (mbi.Protect & 0xEE):
                if not writable or (mbi.Protect & 0x04 or mbi.Protect & 0x08):
                    out.append((mbi.BaseAddress or 0, mbi.RegionSize))
            addr = (mbi.BaseAddress or 0) + mbi.RegionSize
        return out

    def va(self, rva):
        return self.base + rva


class FireRateMixin:
    """运行时射速倍率：包装每帧一次的玩家射击排程函数。"""
    def _fire_sites_original(self, cfg):
        base = self.gm.base
        target = base + cfg['tick_rva']
        for rva in cfg['sites']:
            addr = base + rva
            raw = self.gm.read(addr, 5)
            if raw[0] != 0xE8:
                return False
            rel = struct.unpack('<i', raw[1:5])[0]
            if addr + 5 + rel != target:
                return False
        return True

    def apply_fire_rate_multiplier(self, factor):
        factor = float(factor)
        if not (FIRE_RATE_MIN <= factor <= FIRE_RATE_MAX):
            raise ValueError(t('error.fire_range'))
        factor_milli = int(round(factor * 1000))
        cfg = (getattr(self, 'profile', None) or {}).get('fire_rate')
        if not cfg:
            raise RuntimeError(t('error.fire_not_supported'))
        if getattr(self, 'fire_applied', False):
            self.gm.w32(self.fire_page + FIRE_RATE_MULT_OFF, factor_milli)
            self.fire_factor = factor
            return
        if not self._fire_sites_original(cfg):
            raise RuntimeError(t('error.fire_sites'))
        page = k32.VirtualAllocEx(
            self.gm.h, None, FIRE_RATE_PAGE_SIZE, 0x3000, 0x40)
        if not page:
            raise RuntimeError(t('error.fire_page', err=ctypes.get_last_error()))
        undo = []
        try:
            self.gm.w32(page + FIRE_RATE_MULT_OFF, factor_milli)
            self.gm.w32(page + FIRE_RATE_ACC_OFF, 0)
            code = build_fire_rate_wrapper(
                page, self.gm.base + cfg['tick_rva'],
                cfg.get('conv', 'ecx'), int(cfg.get('ret_bytes', 0)))
            self.gm.write(page, code)
            k32.FlushInstructionCache(
                self.gm.h, ctypes.c_void_p(page), len(code))
            for rva in cfg['sites']:
                addr = self.gm.base + rva
                old = self.gm.read(addr, 5)
                new = b'\xe8' + struct.pack('<i', page - (addr + 5))
                self.gm.write(addr, new)
                undo.append((addr, old))
            self.fire_page = page
            self.fire_undo = undo
            self.fire_factor = factor
            self.fire_applied = True
        except Exception:
            for addr, old in reversed(undo):
                try:
                    self.gm.write(addr, old)
                except Exception:
                    pass
            k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
            self.fire_page = 0
            self.fire_undo = []
            self.fire_factor = 1.0
            self.fire_applied = False
            raise

    def revert_fire_rate_multiplier(self):
        if not getattr(self, 'fire_applied', False):
            return
        restored = False
        try:
            for addr, old in reversed(self.fire_undo):
                self.gm.write(addr, old)
            restored = True
        finally:
            if restored and self.fire_page:
                k32.VirtualFreeEx(
                    self.gm.h, ctypes.c_void_p(self.fire_page), 0, 0x8000)
            if restored:
                self.fire_page = 0
                self.fire_undo = []
                self.fire_factor = 1.0
                self.fire_applied = False


class Backend(FireRateMixin):
    """TH20 的内存修改逻辑（不依赖 tkinter）。"""

    def __init__(self, gm, profile=None):
        self.gm = gm
        self.profile = profile or {}
        self.mgr = gm.va(RVA_MGR)
        self.player = 0
        self.sht = 0
        self.file_patched32 = self._detect_file_patch()
        self.runtime32_applied = False
        self.damage_applied = False
        self.damage_page = 0
        self.damage_factor = 1000
        self.damage_undo = []
        self.speed_applied = False
        self.speed_page = 0
        self.speed_factor = 1.0
        self.speed_undo = []
        self.fire_applied = False
        self.fire_page = 0
        self.fire_undo = []
        self.fire_factor = 1.0
        self.max_lives = MAX_LIVES
        self.max_bombs = MAX_BOMBS

    # ---------- 基础读取 ----------
    def status(self):
        st = self.gm.r32(self.mgr + MGR_STATUS_PTR)
        if not (0x10000 <= st <= 0x7FFFFFFF):
            raise OSError(t('error.status_invalid'))
        return st

    def _detect_file_patch(self):
        try:
            a = self.gm.read(self.gm.base + (0x4993BC - 0x400000), 4)
            b = self.gm.read(self.gm.base + (0x4B5043 - 0x400000), 5)
            return a == bytes.fromhex('800C0000') and b == bytes.fromhex('E8BD6EFFFF')
        except Exception:
            return False

    def read_state(self):
        st = self.status()
        d = self.gm.read(st, 0xDC)
        return {
            'status': st,
            'score': struct.unpack_from('<Q', d, OFF_SCORE)[0],
            'power': struct.unpack_from('<i', d, OFF_POWER)[0],
            'maxpower': struct.unpack_from('<i', d, OFF_MAXPOWER)[0],
            'lives': struct.unpack_from('<i', d, OFF_LIVES)[0],
            'maxhearts': struct.unpack_from('<i', d, OFF_MAXHEARTS)[0],
            'lifefrag': struct.unpack_from('<i', d, OFF_LIFEFRAG)[0],
            'bombs': struct.unpack_from('<i', d, OFF_BOMBS)[0],
            'bombfrag': struct.unpack_from('<i', d, OFF_BOMBFRAG)[0],
            'maxstars': struct.unpack_from('<i', d, OFF_MAXSTARS)[0],
        }

    # ---------- 设置 ----------
    def set_power(self, value_100):
        value_100 = max(0, min(ORIGINAL_MAX_POWER, int(value_100)))
        st = self.status()
        self.gm.w32(st + OFF_POWER, value_100)
        return self._sync_power_options()

    def _sync_power_options(self):
        """按新火力立即重建子机；仅写 power 字段时游戏不会自己重算档位。"""
        try:
            if not self._validate_player():
                if self.find_player() is None:
                    return False
            return self.gm.call_function(
                self.gm.base + RVA_OPTION_REBUILD, self.player, (0xFFFFFFFF,))
        except Exception:
            return False

    def set_lives(self, value):
        value = max(0, min(self.max_lives, value))
        st = self.status()
        self.gm.w32(st + OFF_LIVES, value)
        self._refresh_hud_icons('lives', value)

    def set_bombs(self, value):
        value = max(0, min(self.max_bombs, value))
        st = self.status()
        self.gm.w32(st + OFF_BOMBS, value)
        self._refresh_hud_icons('bombs', value)

    def _refresh_hud_icons(self, kind, full):
        """直接刷新 HUD 心形/星形动画，等价于游戏调用 hud::set_lives/set_bombs。

        游戏原版的 HUD 图标由 FrontInf 的 7 个 Animation 维护：事件2=满，
        7/8/9=0..2格碎片，3=空，5=隐藏。只写 status 字段时这些动画不会立刻变化，
        要等死亡/放符卡触发游戏自己刷新；这里在写入后同步设置它们。
        """
        try:
            st = self.status()
            if kind == 'lives':
                fragments = self.gm.ri32(st + OFF_LIFEFRAG)
                maximum = self.gm.ri32(st + OFF_MAXHEARTS)
                anims_off = HUD_LIFE_ANIMS
            else:
                fragments = self.gm.ri32(st + OFF_BOMBFRAG)
                maximum = self.gm.ri32(st + OFF_MAXSTARS)
                anims_off = HUD_BOMB_ANIMS
            hud = self.gm.r32(self.gm.base + RVA_HUD_CONTROLLER)
            if not hud:
                return False
            ptrs = struct.unpack('<7I', self.gm.read(hud + anims_off, 28))

            full = max(0, min(7, int(full)))
            maximum = max(0, min(7, int(maximum)))
            fragments = max(0, min(2, int(fragments)))
            events = []
            i = 0
            while i < full:
                events.append(2)        # 满
                i += 1
            if i < maximum:
                events.append(fragments + 7)  # 0..2 格碎片
                i += 1
            while i < maximum:
                events.append(3)        # 空
                i += 1
            while i < 7:
                events.append(5)        # 隐藏
                i += 1

            position = struct.pack('<fff', float((7 - maximum) * 28), 0.0, 0.0)
            for anim, event in zip(ptrs, events):
                if not anim:
                    continue
                try:
                    # HUD 图标动画没有 interrupt 回调；有回调的对象不能只改字段。
                    if self.gm.r32(anim + ANIM_CALLBACK) != 0:
                        continue
                    self.gm.write(anim + ANIM_POS, position)
                    self.gm.w32(anim + ANIM_INTERRUPT, event)
                except Exception:
                    continue
            return True
        except Exception:
            return False

    def set_score(self, value):
        st = self.status()
        value = max(0, min(0xFFFFFFFFFFFFFFFF, value))
        self.gm.w64(st + OFF_SCORE, value)
        self.gm.w64(self.mgr + MGR_SCORE_MIRROR, value)

    # ---------- 运行时 32P 解锁（不改文件） ----------
    def _patch(self, apply=True):
        for va, old_hex, new_hex in PATCHES_32P:
            old = bytes.fromhex(old_hex)
            new = bytes.fromhex(new_hex)
            addr = self.gm.base + (va - 0x400000)
            cur = self.gm.read(addr, len(old))
            want_from = old if apply else new
            want_to = new if apply else old
            if cur == want_to:
                continue
            if cur != want_from:
                raise RuntimeError(t('error.patch_verify', addr='%#x' % va))
            self.gm.write(addr, want_to)

    def find_player(self):
        """扫描内存找到真正的 Player 对象（其 +0x2208 为已加载的 .sht 数据）。"""
        needle = struct.pack('<I', self.mgr)
        for start, size in self.gm.regions(writable=True):
            off = 0
            while off < size:
                chunk = min(8 * 1024 * 1024, size - off)
                data = self.gm.try_read(start + off, chunk)
                if data:
                    j = data.find(needle)
                    while j >= 0:
                        loc = start + off + j
                        cand = loc - 0x14858
                        if cand > 0:
                            shtp = self.gm.try_read(cand + 0x2208, 4)
                            if shtp and len(shtp) == 4:
                                sht = struct.unpack('<I', shtp)[0]
                                head = self.gm.try_read(sht, 4) if sht > 0x10000 else None
                                if head and head[:2] == b'\x07\x00':
                                    self.player = cand
                                    self.sht = sht
                                    return sht
                        j = data.find(needle, j + 1)
                off += chunk
        self.player = 0
        self.sht = 0
        return None

    def _validate_player(self):
        if not self.player or not self.sht:
            return False
        try:
            p = self.gm.r32(self.player + 0x2208)
            if p != self.sht:
                return False
            head = self.gm.try_read(self.sht, 2)
            return bool(head and head == b'\x07\x00')
        except Exception:
            return False

    def ensure_runtime32(self, state=None):
        if not self._validate_player():
            if self.find_player() is None:
                return False
        try:
            sht_word = struct.unpack('<h', self.gm.read(self.sht + 0x20, 2))[0]
            if sht_word != 32:
                self.gm.write(self.sht + 0x20, struct.pack('<h', 32))
            if state is None:
                state = self.read_state()
            if state['maxpower'] != MAX_POWER:
                self.gm.w32(state['status'] + OFF_MAXPOWER, MAX_POWER)
            return True
        except Exception:
            return False

    def apply_runtime32(self):
        if self.runtime32_applied:
            return
        if self.file_patched32:
            self.runtime32_applied = False
            return
        self._patch(True)
        self.runtime32_applied = True
        self.ensure_runtime32()

    def revert_runtime32(self):
        if not self.runtime32_applied:
            return
        try:
            if self._validate_player():
                self.gm.write(self.sht + 0x20, struct.pack('<h', 4))
            st = self.status()
            self.gm.w32(st + OFF_MAXPOWER, ORIGINAL_MAX_POWER)
            if self.gm.ri32(st + OFF_POWER) > ORIGINAL_MAX_POWER:
                self.gm.w32(st + OFF_POWER, ORIGINAL_MAX_POWER)
            self._patch(False)
        finally:
            self.runtime32_applied = False

    # ---------- 运行时伤害倍率（不改文件） ----------
    def _damage_sites_original(self):
        base = self.gm.base
        target = base + RVA_DAMAGE_CALC
        for va in DAMAGE_CALL_SITES:
            addr = base + (va - 0x400000)
            raw = self.gm.read(addr, 5)
            if raw[0] != 0xE8:
                return False
            rel = struct.unpack('<i', raw[1:5])[0]
            if addr + 5 + rel != target:
                return False
        return True

    def apply_damage_multiplier(self, factor_milli):
        if not (DAMAGE_MIN_MILLI <= int(factor_milli) <= DAMAGE_MAX_MILLI):
            raise ValueError(t('error.damage_range'))
        factor_milli = int(factor_milli)
        base = self.gm.base
        if self.damage_applied:
            self.gm.w32(self.damage_page + DAMAGE_MULT_OFF, factor_milli)
            self.damage_factor = factor_milli
            return

        if not self._damage_sites_original():
            raise RuntimeError(t('error.damage_sites'))
        page = k32.VirtualAllocEx(self.gm.h, None, DAMAGE_PAGE_SIZE, 0x3000, 0x40)
        if not page:
            raise RuntimeError(t('error.damage_page', err=ctypes.get_last_error()))
        undo = []
        try:
            self.gm.w32(page + DAMAGE_MULT_OFF, factor_milli)
            self.gm.w32(page + DAMAGE_RET_OFF, 0)
            code = build_damage_wrapper(page, base)
            self.gm.write(page, code)
            k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(page), len(code))
            for va in DAMAGE_CALL_SITES:
                addr = base + (va - 0x400000)
                old = self.gm.read(addr, 5)
                new = b'\xe8' + struct.pack('<i', page - (addr + 5))
                self.gm.write(addr, new)
                undo.append((addr, old))
            self.damage_page = page
            self.damage_undo = undo
            self.damage_factor = factor_milli
            self.damage_applied = True
        except Exception:
            for addr, old in reversed(undo):
                try:
                    self.gm.write(addr, old)
                except Exception:
                    pass
            k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
            self.damage_page = 0
            self.damage_undo = []
            self.damage_factor = 1000
            self.damage_applied = False
            raise

    def revert_damage_multiplier(self):
        if not self.damage_applied:
            return
        restored = False
        try:
            for addr, old in reversed(self.damage_undo):
                self.gm.write(addr, old)
            restored = True
        finally:
            if restored and self.damage_page:
                k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(self.damage_page), 0, 0x8000)
            if restored:
                self.damage_page = 0
                self.damage_undo = []
                self.damage_factor = 1000
                self.damage_applied = False

    # ---------- 运行时移速倍率（不改文件） ----------
    def apply_speed_multiplier(self, factor):
        factor = float(factor)
        if not (SPEED_MIN <= factor <= SPEED_MAX):
            raise ValueError(t('error.speed_range'))
        if self.speed_applied:
            self.gm.write(self.speed_page + SPEED_FACTOR_OFF,
                          struct.pack('<f', factor))
            self.speed_factor = factor
            return
        base = self.gm.base
        for va, expected in SPEED_PATCH_SITES:
            addr = base + (va - 0x400000)
            if self.gm.read(addr, len(expected)) != expected:
                raise RuntimeError(t('error.speed_verify_residual', addr='%#x' % va))
        page = k32.VirtualAllocEx(self.gm.h, None, SPEED_PAGE_SIZE, 0x3000, 0x04)
        if not page:
            raise RuntimeError(t('error.speed_page', err=ctypes.get_last_error()))
        undo = []
        try:
            factor_addr = page + SPEED_FACTOR_OFF
            self.gm.write(factor_addr, struct.pack('<f', factor))
            for va, expected in SPEED_PATCH_SITES:
                addr = base + (va - 0x400000)
                # f3 0f 59 05 <abs32> = mulss xmm0,dword ptr [factor_addr]
                new = b'\xf3\x0f\x59\x05' + struct.pack('<I', factor_addr)
                old = self.gm.read(addr, len(new))
                if old != expected:
                    raise RuntimeError(t('error.speed_verify', addr='%#x' % va))
                self.gm.write(addr, new)
                undo.append((addr, old))
            k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(base + 0x1000),
                                      0x16A47B)
            self.speed_page = page
            self.speed_undo = undo
            self.speed_factor = factor
            self.speed_applied = True
        except Exception:
            for addr, old in reversed(undo):
                try:
                    self.gm.write(addr, old)
                except Exception:
                    pass
            k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
            self.speed_page = 0
            self.speed_undo = []
            self.speed_factor = 1.0
            self.speed_applied = False
            raise

    def revert_speed_multiplier(self):
        if not self.speed_applied:
            return
        restored = False
        try:
            for addr, old in reversed(self.speed_undo):
                self.gm.write(addr, old)
            restored = True
            k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(self.gm.base + 0x1000),
                                      0x16A47B)
        finally:
            if restored and self.speed_page:
                k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(self.speed_page), 0, 0x8000)
            if restored:
                self.speed_page = 0
                self.speed_undo = []
                self.speed_factor = 1.0
                self.speed_applied = False


class LegacyBackend(FireRateMixin):
    """TH15 / TH16 / TH18 的数值后端。

    这三个作品的火力/残机/符卡保存在静态全局变量里（TH15、TH16），或保存在全局状态结构
    0x4CCCDC 的字段中（TH18）。界面沿用同一套读写接口；数值、HUD 刷新、子机重建和
    运行时伤害/移速倍率都由各作独立档案驱动。不提供 32P、子机扩容和分数修改。
    """

    def __init__(self, gm, profile):
        self.gm = gm
        self.profile = profile
        self.max_lives = int(profile.get('max_lives', 7))
        self.max_bombs = int(profile.get('max_bombs', 7))
        self.max_power = 400
        self.file_patched32 = False
        self.runtime32_applied = False
        self.damage_applied = False
        self.damage_page = 0
        self.damage_factor = 1000
        self.damage_undo = []
        self.speed_applied = False
        self.speed_page = 0
        self.speed_factor = 1.0
        self.speed_undo = []
        self.fire_applied = False
        self.fire_page = 0
        self.fire_undo = []
        self.fire_factor = 1.0

    def _addr(self, key):
        return self.gm.base + self.profile[key]

    def read_state(self):
        return {
            'status': 0,
            'score': None,
            'power': self.gm.ri32(self._addr('power_rva')),
            'maxpower': self.max_power,
            'lives': self.gm.ri32(self._addr('lives_rva')),
            'maxhearts': self.max_lives,
            'lifefrag': 0,
            'bombs': self.gm.ri32(self._addr('bombs_rva')),
            'bombfrag': 0,
            'maxstars': self.max_bombs,
        }

    def set_power(self, value_100):
        self.gm.w32(self._addr('power_rva'),
                    max(0, min(self.max_power, int(value_100))))
        return self._sync_power_options()

    def _sync_power_options(self):
        """仅改静态 power 不会自动重排子机，调用各作自己的重建函数。"""
        cfg = self.profile.get('power_sync')
        if not cfg:
            return False
        try:
            p = self.gm.r32(self.gm.base + cfg['ctrl_rva'])
            if not p:
                return False
            args = (p,) if cfg.get('push_player') else ()
            return self.gm.call_function(
                self.gm.base + cfg['fn_rva'], p + cfg.get('player_off', 0), args)
        except Exception:
            return False

    # ---------- 旧作运行时伤害倍率 ----------
    def _damage_sites_original(self):
        cfg = self.profile.get('damage')
        if not cfg:
            return False
        base = self.gm.base
        target = base + cfg['fn_rva']
        for rva in cfg['sites']:
            addr = base + rva
            raw = self.gm.read(addr, 5)
            if raw[0] != 0xE8:
                return False
            rel = struct.unpack('<i', raw[1:5])[0]
            if addr + 5 + rel != target:
                return False
        return True

    def _damage_cap_original(self):
        cfg = self.profile.get('damage') or {}
        expected = cfg.get('cap_bytes')
        if not expected:
            return True
        try:
            raw = self.gm.read(self.gm.base + cfg['cap_rva'], len(expected))
        except Exception:
            return False
        return raw == expected

    def _damage_return_hook_original(self, hook):
        expected = hook.get('bytes') or b''
        if not expected:
            return False
        try:
            raw = self.gm.read(self.gm.base + hook['rva'], len(expected))
        except Exception:
            return False
        return raw == expected

    def _apply_damage_return_hook(self, cfg, hook, factor_milli):
        """TH11/TH12：在最终伤害汇合点乘倍率，绕过调用方已有的曲线上限。"""
        if not self._damage_return_hook_original(hook):
            raise RuntimeError(t('error.damage_return_hook'))
        expected = hook['bytes']
        page = k32.VirtualAllocEx(self.gm.h, None, DAMAGE_PAGE_SIZE, 0x3000, 0x40)
        if not page:
            raise RuntimeError(t('error.damage_page', err=ctypes.get_last_error()))
        undo = []
        try:
            self.gm.w32(page + DAMAGE_MULT_OFF, factor_milli)
            stub_addr = page + DAMAGE_CAP_STUB_OFF
            stub = build_damage_return_stub(
                stub_addr, page + DAMAGE_MULT_OFF,
                self.gm.base + hook['resume_rva'], hook.get('post', b''))
            self.gm.write(stub_addr, stub)
            k32.FlushInstructionCache(
                self.gm.h, ctypes.c_void_p(stub_addr), len(stub))
            addr = self.gm.base + hook['rva']
            old = self.gm.read(addr, len(expected))
            if old != expected:
                raise RuntimeError(t('error.damage_return_hook'))
            new = b'\xe9' + struct.pack('<i', stub_addr - (addr + 5))
            new += b'\x90' * (len(expected) - 5)
            self.gm.write(addr, new)
            k32.FlushInstructionCache(
                self.gm.h, ctypes.c_void_p(addr), len(new))
            undo.append((addr, old))
            self.damage_page = page
            self.damage_undo = undo
            self.damage_factor = factor_milli
            self.damage_applied = True
        except Exception:
            for a, old in reversed(undo):
                try:
                    self.gm.write(a, old)
                except Exception:
                    pass
            k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
            self.damage_page = 0
            self.damage_undo = []
            self.damage_factor = 1000
            self.damage_applied = False
            raise

    def apply_damage_multiplier(self, factor_milli):
        cfg = self.profile.get('damage')
        if not cfg:
            raise RuntimeError(t('error.damage_not_supported'))
        if not (DAMAGE_MIN_MILLI <= int(factor_milli) <= DAMAGE_MAX_MILLI):
            raise ValueError(t('error.damage_range'))
        factor_milli = int(factor_milli)
        base = self.gm.base
        if self.damage_applied:
            self.gm.w32(self.damage_page + DAMAGE_MULT_OFF, factor_milli)
            self.damage_factor = factor_milli
            return
        hook = cfg.get('return_hook')
        if hook:
            self._apply_damage_return_hook(cfg, hook, factor_milli)
            return
        if not self._damage_sites_original():
            raise RuntimeError(t('error.damage_sites'))
        if not self._damage_cap_original():
            raise RuntimeError(t('error.damage_cap_sites'))
        page = k32.VirtualAllocEx(self.gm.h, None, DAMAGE_PAGE_SIZE, 0x3000, 0x40)
        if not page:
            raise RuntimeError(t('error.damage_page', err=ctypes.get_last_error()))
        undo = []
        try:
            self.gm.w32(page + DAMAGE_MULT_OFF, factor_milli)
            self.gm.w32(page + DAMAGE_RET_OFF, 0)
            code = build_damage_wrapper(page, base, cfg['fn_rva'])
            self.gm.write(page, code)
            k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(page), len(code))
            for rva in cfg['sites']:
                addr = base + rva
                old = self.gm.read(addr, 5)
                new = b'\xe8' + struct.pack('<i', page - (addr + 5))
                self.gm.write(addr, new)
                k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(addr), 5)
                undo.append((addr, old))
            cap_bytes = cfg.get('cap_bytes')
            if cap_bytes:
                cap_addr = base + cfg['cap_rva']
                cap_old = self.gm.read(cap_addr, len(cap_bytes))
                if cap_old != cap_bytes:
                    raise RuntimeError(t('error.damage_cap_sites'))
                stub_addr = page + DAMAGE_CAP_STUB_OFF
                stub = build_damage_cap_stub(
                    stub_addr, page + DAMAGE_MULT_OFF,
                    base + cfg['cap_resume_rva'],
                    cfg.get('cap_base', 70),
                    int(cfg.get('cap_local_off', -0x18)))
                self.gm.write(stub_addr, stub)
                k32.FlushInstructionCache(
                    self.gm.h, ctypes.c_void_p(stub_addr), len(stub))
                new_cap = b'\xe9' + struct.pack('<i', stub_addr - (cap_addr + 5))
                new_cap += b'\x90' * (len(cap_bytes) - 5)
                self.gm.write(cap_addr, new_cap)
                k32.FlushInstructionCache(
                    self.gm.h, ctypes.c_void_p(cap_addr), len(new_cap))
                undo.append((cap_addr, cap_old))
            self.damage_page = page
            self.damage_undo = undo
            self.damage_factor = factor_milli
            self.damage_applied = True
        except Exception:
            for addr, old in reversed(undo):
                try:
                    self.gm.write(addr, old)
                except Exception:
                    pass
            k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
            self.damage_page = 0
            self.damage_undo = []
            self.damage_factor = 1000
            self.damage_applied = False
            raise

    def revert_damage_multiplier(self):
        if not self.damage_applied:
            return
        restored = False
        try:
            for addr, old in reversed(self.damage_undo):
                self.gm.write(addr, old)
                k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(addr), len(old))
            restored = True
        finally:
            if restored and self.damage_page:
                k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(self.damage_page), 0, 0x8000)
            if restored:
                self.damage_page = 0
                self.damage_undo = []
                self.damage_factor = 1000
                self.damage_applied = False

    # ---------- 旧作运行时移速倍率 ----------
    def apply_speed_multiplier(self, factor):
        sites = self.profile.get('speed_sites')
        if not sites:
            raise RuntimeError(t('error.speed_not_supported'))
        factor = float(factor)
        if not (SPEED_MIN <= factor <= SPEED_MAX):
            raise ValueError(t('error.speed_range'))
        if self.speed_applied:
            self.gm.write(self.speed_page + SPEED_FACTOR_OFF, struct.pack('<f', factor))
            self.speed_factor = factor
            return
        base = self.gm.base
        for rva, expected in sites:
            addr = base + rva
            if self.gm.read(addr, len(expected)) != expected:
                raise RuntimeError(t('error.speed_verify_residual', addr='%#x' % (base + rva)))
        page = k32.VirtualAllocEx(self.gm.h, None, SPEED_PAGE_SIZE, 0x3000, 0x04)
        if not page:
            raise RuntimeError(t('error.speed_page', err=ctypes.get_last_error()))
        undo = []
        try:
            factor_addr = page + SPEED_FACTOR_OFF
            self.gm.write(factor_addr, struct.pack('<f', factor))
            for rva, expected in sites:
                addr = base + rva
                # f3 0f 10 15 <abs32> = movss xmm2,dword ptr [factor_addr]
                new = b'\xf3\x0f\x10\x15' + struct.pack('<I', factor_addr)
                old = self.gm.read(addr, len(new))
                if old != expected:
                    raise RuntimeError(t('error.speed_verify', addr='%#x' % (base + rva)))
                self.gm.write(addr, new)
                k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(addr), len(new))
                undo.append((addr, old))
            self.speed_page = page
            self.speed_undo = undo
            self.speed_factor = factor
            self.speed_applied = True
        except Exception:
            for addr, old in reversed(undo):
                try:
                    self.gm.write(addr, old)
                except Exception:
                    pass
            k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
            self.speed_page = 0
            self.speed_undo = []
            self.speed_factor = 1.0
            self.speed_applied = False
            raise

    def revert_speed_multiplier(self):
        if not self.speed_applied:
            return
        restored = False
        try:
            for addr, old in reversed(self.speed_undo):
                self.gm.write(addr, old)
                k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(addr), len(old))
            restored = True
        finally:
            if restored and self.speed_page:
                k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(self.speed_page), 0, 0x8000)
            if restored:
                self.speed_page = 0
                self.speed_undo = []
                self.speed_factor = 1.0
                self.speed_applied = False

    def set_lives(self, value):
        self.gm.w32(self._addr('lives_rva'),
                    max(0, min(self.max_lives, int(value))))
        self._refresh_hud_icons('lives')

    def set_bombs(self, value):
        self.gm.w32(self._addr('bombs_rva'),
                    max(0, min(self.max_bombs, int(value))))
        self._refresh_hud_icons('bombs')

    def _refresh_hud_icons(self, which):
        """调用游戏自身的 HUD 通知函数，让图标立即跟随刚写入的数值。

        TH15/TH16：残机、符卡图标都需要主动通知。TH18：两种图标也需要通知，
        且通知函数多一个「当前图标上限」参数。这里在目标进程中临时执行一小段调用桩，
        参数顺序与游戏自己的调用一致。
        """
        profile = self.profile
        try:
            base = self.gm.base
            if which == 'lives':
                if 'hud_lives_fn_rva' not in profile:
                    return
                ctrl = self.gm.r32(base + profile['hud_controller_rva'])
                fn_rva = profile['hud_lives_fn_rva']
                frag_rva = profile['hud_lives_frag_rva']
                count = self.gm.ri32(base + profile['lives_rva'])
            else:
                if 'hud_bombs_fn_rva' not in profile:
                    return
                fn_rva = profile['hud_bombs_fn_rva']
                frag_rva = profile['hud_bombs_frag_rva']
                count = self.gm.ri32(base + profile['bombs_rva'])
                if 'hud_bombs_ctrl_rva' in profile:
                    ctrl = self.gm.r32(base + profile['hud_bombs_ctrl_rva'])
                else:
                    ctrl = self.gm.r32(base + profile['hud_controller_rva'])
            if not ctrl:
                return
            frag = max(0, self.gm.ri32(base + frag_rva))
            args = [count, frag]
            if which == 'lives' and 'hud_lives_max_rva' in profile:
                args.append(self.gm.ri32(base + profile['hud_lives_max_rva']))
            if which == 'bombs' and 'hud_bombs_max_rva' in profile:
                args.append(self.gm.ri32(base + profile['hud_bombs_max_rva']))
            self._invoke_hud_helper(base + fn_rva, ctrl, args)
        except Exception:
            # 图标刷新是锦上添花，失败不应让已经成功的数值写入报错。
            pass

    def _invoke_hud_helper(self, fn, ctrl, args):
        page = None
        thread = None
        try:
            page = k32.VirtualAllocEx(self.gm.h, None, 0x1000, 0x3000, 0x40)
            if not page:
                raise OSError(t('error.virtual_alloc'))
            stub = bytearray(b'\xb9' + struct.pack('<I', ctrl))
            # stdcall 参数从右向左入栈：第三个参数、第二个、第一个。
            for arg in reversed(args):
                stub += b'\x68' + struct.pack('<I', arg)
            stub += (b'\xb8' + struct.pack('<I', fn) +
                     b'\xff\xd0' +       # call eax
                     b'\x31\xc0' +       # xor eax,eax
                     b'\xc2\x04\x00')    # ret 4（清理线程入口参数）
            self.gm.write(page, bytes(stub))
            k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(page), len(stub))
            tid = wt.DWORD()
            thread = k32.CreateRemoteThread(
                self.gm.h, None, 0, ctypes.c_void_p(page), None, 0,
                ctypes.byref(tid))
            if not thread:
                raise OSError(t('error.create_remote_thread'))
            waited = k32.WaitForSingleObject(thread, 1000)
            if waited == 0:
                code = wt.DWORD()
                k32.GetExitCodeThread(thread, ctypes.byref(code))
                k32.CloseHandle(thread)
                thread = None
                k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
                page = None
            # 超时则保留页面，避免在线程仍可能执行时释放它。
        finally:
            if thread:
                try:
                    k32.CloseHandle(thread)
                except Exception:
                    pass

    def set_power_synced(self, value_100):
        self.set_power(value_100)
        return None


def speed_targets(gm, cfg):
    """返回需要缩放的玩家速度所在地址列表（直接对象、指针或指针链）。"""
    chains = cfg.get('ptr_chains')
    if chains:
        out = []
        for ch in chains:
            try:
                p = gm.r32(ch['base'] + ch.get('off', 0))
            except Exception:
                p = 0
            if p and p not in out:
                out.append(p)
        return out
    if cfg.get('ptr'):
        p = gm.r32(cfg['ptr'])
        return [p] if p else []
    if cfg.get('base'):
        return [cfg['base']]
    return []


class MultiplierMixin(FireRateMixin):
    """旧作通用运行时倍率：伤害调用点包装 + 移速加载指令替换。

    需要后端在 __init__ 中准备 damage_page/damage_undo/damage_factor、
    speed_page/speed_undo/speed_factor，以及档案中的 damage/speed_sites
    （RVA，相对于模块基址）与 damage_applied/speed_applied 标志。
    """
    def _damage_sites_original(self):
        cfg = self.profile.get('damage')
        if not cfg:
            return False
        base = self.gm.base
        target = base + cfg['fn_rva']
        for rva in cfg['sites']:
            addr = base + rva
            raw = self.gm.read(addr, 5)
            if raw[0] != 0xE8:
                return False
            rel = struct.unpack('<i', raw[1:5])[0]
            if addr + 5 + rel != target:
                return False
        return True

    def _damage_cap_original(self):
        cfg = self.profile.get('damage') or {}
        expected = cfg.get('cap_bytes')
        if not expected:
            return True
        try:
            raw = self.gm.read(self.gm.base + cfg['cap_rva'], len(expected))
        except Exception:
            return False
        return raw == expected

    def _damage_return_hook_original(self, hook):
        expected = hook.get('bytes') or b''
        if not expected:
            return False
        try:
            raw = self.gm.read(self.gm.base + hook['rva'], len(expected))
        except Exception:
            return False
        return raw == expected

    def _apply_damage_return_hook(self, cfg, hook, factor_milli):
        """TH11/TH12：在最终伤害汇合点乘倍率，绕过调用方已有的曲线上限。"""
        if not self._damage_return_hook_original(hook):
            raise RuntimeError(t('error.damage_return_hook'))
        expected = hook['bytes']
        page = k32.VirtualAllocEx(self.gm.h, None, DAMAGE_PAGE_SIZE, 0x3000, 0x40)
        if not page:
            raise RuntimeError(t('error.damage_page', err=ctypes.get_last_error()))
        undo = []
        try:
            self.gm.w32(page + DAMAGE_MULT_OFF, factor_milli)
            stub_addr = page + DAMAGE_CAP_STUB_OFF
            stub = build_damage_return_stub(
                stub_addr, page + DAMAGE_MULT_OFF,
                self.gm.base + hook['resume_rva'], hook.get('post', b''))
            self.gm.write(stub_addr, stub)
            k32.FlushInstructionCache(
                self.gm.h, ctypes.c_void_p(stub_addr), len(stub))
            addr = self.gm.base + hook['rva']
            old = self.gm.read(addr, len(expected))
            if old != expected:
                raise RuntimeError(t('error.damage_return_hook'))
            new = b'\xe9' + struct.pack('<i', stub_addr - (addr + 5))
            new += b'\x90' * (len(expected) - 5)
            self.gm.write(addr, new)
            k32.FlushInstructionCache(
                self.gm.h, ctypes.c_void_p(addr), len(new))
            undo.append((addr, old))
            self.damage_page = page
            self.damage_undo = undo
            self.damage_factor = factor_milli
            self.damage_applied = True
        except Exception:
            for a, old in reversed(undo):
                try:
                    self.gm.write(a, old)
                except Exception:
                    pass
            k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
            self.damage_page = 0
            self.damage_undo = []
            self.damage_factor = 1000
            self.damage_applied = False
            raise

    def apply_damage_multiplier(self, factor_milli):
        cfg = self.profile.get('damage')
        if not cfg:
            raise RuntimeError(t('error.damage_not_supported'))
        if not (DAMAGE_MIN_MILLI <= int(factor_milli) <= DAMAGE_MAX_MILLI):
            raise ValueError(t('error.damage_range'))
        factor_milli = int(factor_milli)
        base = self.gm.base
        if self.damage_applied:
            self.gm.w32(self.damage_page + DAMAGE_MULT_OFF, factor_milli)
            self.damage_factor = factor_milli
            return
        hook = cfg.get('return_hook')
        if hook:
            self._apply_damage_return_hook(cfg, hook, factor_milli)
            return
        if not self._damage_sites_original():
            raise RuntimeError(t('error.damage_sites'))
        if not self._damage_cap_original():
            raise RuntimeError(t('error.damage_cap_sites'))
        page = k32.VirtualAllocEx(self.gm.h, None, DAMAGE_PAGE_SIZE, 0x3000, 0x40)
        if not page:
            raise RuntimeError(t('error.damage_page', err=ctypes.get_last_error()))
        undo = []
        try:
            self.gm.w32(page + DAMAGE_MULT_OFF, factor_milli)
            self.gm.w32(page + DAMAGE_RET_OFF, 0)
            code = build_damage_wrapper(page, base, cfg['fn_rva'])
            self.gm.write(page, code)
            k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(page), len(code))
            for rva in cfg['sites']:
                addr = base + rva
                old = self.gm.read(addr, 5)
                new = b'\xe8' + struct.pack('<i', page - (addr + 5))
                self.gm.write(addr, new)
                k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(addr), 5)
                undo.append((addr, old))
            cap_bytes = cfg.get('cap_bytes')
            if cap_bytes:
                cap_addr = base + cfg['cap_rva']
                cap_old = self.gm.read(cap_addr, len(cap_bytes))
                if cap_old != cap_bytes:
                    raise RuntimeError(t('error.damage_cap_sites'))
                stub_addr = page + DAMAGE_CAP_STUB_OFF
                stub = build_damage_cap_stub(
                    stub_addr, page + DAMAGE_MULT_OFF,
                    base + cfg['cap_resume_rva'],
                    cfg.get('cap_base', 70),
                    int(cfg.get('cap_local_off', -0x18)))
                self.gm.write(stub_addr, stub)
                k32.FlushInstructionCache(
                    self.gm.h, ctypes.c_void_p(stub_addr), len(stub))
                new_cap = b'\xe9' + struct.pack('<i', stub_addr - (cap_addr + 5))
                new_cap += b'\x90' * (len(cap_bytes) - 5)
                self.gm.write(cap_addr, new_cap)
                k32.FlushInstructionCache(
                    self.gm.h, ctypes.c_void_p(cap_addr), len(new_cap))
                undo.append((cap_addr, cap_old))
            self.damage_page = page
            self.damage_undo = undo
            self.damage_factor = factor_milli
            self.damage_applied = True
        except Exception:
            for addr, old in reversed(undo):
                try:
                    self.gm.write(addr, old)
                except Exception:
                    pass
            k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
            self.damage_page = 0
            self.damage_undo = []
            self.damage_factor = 1000
            self.damage_applied = False
            raise

    def revert_damage_multiplier(self):
        if not self.damage_applied:
            return
        restored = False
        try:
            for addr, old in reversed(self.damage_undo):
                self.gm.write(addr, old)
                k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(addr), len(old))
            restored = True
        finally:
            if restored and self.damage_page:
                k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(self.damage_page), 0, 0x8000)
            if restored:
                self.damage_page = 0
                self.damage_undo = []
                self.damage_factor = 1000
                self.damage_applied = False

    def apply_speed_multiplier(self, factor):
        sites = self.profile.get('speed_sites')
        if not sites:
            raise RuntimeError(t('error.speed_not_supported'))
        factor = float(factor)
        if not (SPEED_MIN <= factor <= SPEED_MAX):
            raise ValueError(t('error.speed_range'))
        if self.speed_applied:
            self.gm.write(self.speed_page + SPEED_FACTOR_OFF, struct.pack('<f', factor))
            self.speed_factor = factor
            return
        base = self.gm.base
        for rva, expected in sites:
            addr = base + rva
            if self.gm.read(addr, len(expected)) != expected:
                raise RuntimeError(t('error.speed_verify_residual', addr='%#x' % (base + rva)))
        page = k32.VirtualAllocEx(self.gm.h, None, SPEED_PAGE_SIZE, 0x3000, 0x04)
        if not page:
            raise RuntimeError(t('error.speed_page', err=ctypes.get_last_error()))
        undo = []
        try:
            factor_addr = page + SPEED_FACTOR_OFF
            self.gm.write(factor_addr, struct.pack('<f', factor))
            for rva, expected in sites:
                addr = base + rva
                new = b'\xf3\x0f\x10\x15' + struct.pack('<I', factor_addr)
                old = self.gm.read(addr, len(new))
                if old != expected:
                    raise RuntimeError(t('error.speed_verify', addr='%#x' % (base + rva)))
                self.gm.write(addr, new)
                k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(addr), len(new))
                undo.append((addr, old))
            self.speed_page = page
            self.speed_undo = undo
            self.speed_factor = factor
            self.speed_applied = True
        except Exception:
            for addr, old in reversed(undo):
                try:
                    self.gm.write(addr, old)
                except Exception:
                    pass
            k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(page), 0, 0x8000)
            self.speed_page = 0
            self.speed_undo = []
            self.speed_factor = 1.0
            self.speed_applied = False
            raise

    def revert_speed_multiplier(self):
        if not self.speed_applied:
            return
        restored = False
        try:
            for addr, old in reversed(self.speed_undo):
                self.gm.write(addr, old)
                k32.FlushInstructionCache(self.gm.h, ctypes.c_void_p(addr), len(old))
            restored = True
        finally:
            if restored and self.speed_page:
                k32.VirtualFreeEx(self.gm.h, ctypes.c_void_p(self.speed_page), 0, 0x8000)
            if restored:
                self.speed_page = 0
                self.speed_undo = []
                self.speed_factor = 1.0
                self.speed_applied = False


class TH08Backend(MultiplierMixin):
    """TH07/TH08 早期浮点状态后端。

    两作玩家数值都在带完整性校验的全局状态里：直接写 float 会触发反篡改退出。
    这里调用游戏自带 setter/Add 函数写值并重算校验和，再置 GUI 重画标志刷新 HUD。
    """
    def __init__(self, gm, profile):
        self.gm = gm
        self.profile = profile
        self.max_lives = int(profile.get('max_lives', 8))
        self.max_bombs = int(profile.get('max_bombs', 8))
        self.max_power = int(profile.get('max_power', 128))
        self.file_patched32 = False
        self.runtime32_applied = False
        self.damage_applied = False
        self.speed_applied = False
        self.damage_page = 0
        self.damage_undo = []
        self.damage_factor = 1000
        self.speed_page = 0
        self.speed_undo = []
        self.speed_factor = 1.0
        self.fire_applied = False
        self.fire_page = 0
        self.fire_undo = []
        self.fire_factor = 1.0

    def _state(self):
        if self.profile.get('state_direct'):
            return self.profile['state_obj']
        return self.gm.r32(self.profile['state_obj'] + self.profile['state_inner_ptr'])

    def read_state(self):
        st = self._state()
        fmts = self.profile.get('field_formats',
                                {'power': '<f', 'lives': '<f', 'bombs': '<f'})
        vals = [struct.unpack(fmts[k], self.gm.read(
                    st + self.profile[k + '_off'], struct.calcsize(fmts[k])))[0]
                for k in ('power', 'lives', 'bombs')]
        return {
            'status': st, 'score': None,
            'power': int(round(vals[0])), 'maxpower': self.max_power,
            'lives': int(vals[1]), 'maxhearts': self.max_lives, 'lifefrag': 0,
            'bombs': int(vals[2]), 'bombfrag': 0, 'maxstars': self.max_bombs,
        }

    def set_power(self, value_100):
        return self._apply('power', value_100, self.max_power)

    def set_lives(self, value):
        return self._apply('lives', value, self.max_lives)

    def set_bombs(self, value):
        return self._apply('bombs', value, self.max_bombs)

    def _apply(self, field, value, limit):
        target = max(0, min(limit, int(value)))
        cur = self.read_state()[field]
        if target == cur:
            self._arm_hud_flags()
            return True
        if self.profile.get('direct_mode'):
            fmt = self.profile['field_formats'][field]
            self.gm.write(self._state() + self.profile[field + '_off'],
                          struct.pack(fmt, target))
            ok = True
        elif self.profile.get('add_mode'):
            rva = self.profile['add_%s_rva' % field]
            arg = target - cur
            ok = self.gm.call_function(
                self.gm.base + rva, self.profile['state_obj'], (arg,))
        else:
            rva = self.profile['set_%s_rva' % field]
            arg = target
            ok = self.gm.call_function(
                self.gm.base + rva, self.profile['state_obj'], (arg,))
        self._arm_hud_flags()
        return ok

    def _arm_hud_flags(self):
        """让游戏下一帧重画星标/火力文字（HUD 区域平时不重绘）。"""
        try:
            addr = self.profile['gui_obj'] + self.profile['gui_flags_off']
            cur = self.gm.r32(addr)
            self.gm.w32(addr, (cur & ~0x3F) | 0x2A)
            return True
        except Exception:
            return False

    def set_power_synced(self, value_100):
        return self.set_power(value_100)

    # ---------- 移速倍率（玩家速度字段缩放模式） ----------
    def _speed_fields_apply(self, factor):
        cfg = self.profile['speed_fields']
        factor = float(factor)
        if not (SPEED_MIN <= factor <= SPEED_MAX):
            raise ValueError(t('error.speed_range'))
        targets = speed_targets(self.gm, cfg)
        if not targets:
            raise RuntimeError(t('error.player_not_found_speed'))
        offs = cfg['offsets']
        fmt = cfg.get('fmt', '<i')
        size = struct.calcsize(fmt)
        bases = getattr(self, '_speed_bases', {}) if self.speed_applied else {}
        if not isinstance(bases, dict):
            bases = {}
        wrote = False
        for ptr in targets:
            if ptr not in bases or not any(bases[ptr]):
                cur = [struct.unpack(fmt, self.gm.read(ptr + o, size))[0]
                       for o in offs]
                if not any(cur):
                    continue
                bases[ptr] = cur
            for o, base in zip(offs, bases[ptr]):
                val = base * factor
                if fmt not in ('<f', 'f'):
                    val = int(round(val))
                self.gm.write(ptr + o, struct.pack(fmt, val))
            wrote = True
        if not wrote:
            if self.speed_applied:
                return False
            raise RuntimeError(t('error.speed_not_init'))
        self._speed_bases = bases
        self.speed_factor = factor
        self.speed_applied = True
        return True

    def _native_mult_ptr(self, cfg):
        ptr = cfg.get('base') or self.gm.r32(cfg.get('ptr', 0))
        if not ptr:
            raise RuntimeError(t('error.player_not_found_mult'))
        return ptr

    def _native_mult_write(self, field, value):
        cfg = self.profile['native_multipliers']
        self.gm.write(self._native_mult_ptr(cfg) + cfg[field + '_off'],
                      struct.pack(cfg.get('fmt', '<f'), value))

    def apply_damage_multiplier(self, factor_milli):
        if self.profile.get('native_multipliers'):
            if not (DAMAGE_MIN_MILLI <= int(factor_milli) <= DAMAGE_MAX_MILLI):
                raise ValueError(t('error.damage_range'))
            fm = int(factor_milli)
            self._native_mult_write('damage', fm / 1000.0)
            self.damage_factor = fm
            self.damage_applied = True
            return
        return MultiplierMixin.apply_damage_multiplier(self, factor_milli)

    def revert_damage_multiplier(self):
        if self.profile.get('native_multipliers'):
            if self.damage_applied:
                try:
                    self._native_mult_write('damage', 1.0)
                except Exception:
                    pass
                self.damage_applied = False
                self.damage_factor = 1000
            return
        MultiplierMixin.revert_damage_multiplier(self)

    def reapply_damage(self):
        if self.damage_applied and self.profile.get('native_multipliers'):
            try:
                self._native_mult_write('damage', self.damage_factor / 1000.0)
            except Exception:
                pass

    def apply_speed_multiplier(self, factor):
        if self.profile.get('native_multipliers'):
            factor = float(factor)
            if not (SPEED_MIN <= factor <= SPEED_MAX):
                raise ValueError(t('error.speed_range'))
            self._native_mult_write('speed', factor)
            self.speed_factor = factor
            self.speed_applied = True
            return True
        if self.profile.get('speed_fields'):
            return self._speed_fields_apply(factor)
        return MultiplierMixin.apply_speed_multiplier(self, factor)

    def reapply_speed(self):
        if self.speed_applied and self.profile.get('native_multipliers'):
            try:
                self._native_mult_write('speed', self.speed_factor)
            except Exception:
                pass
            return
        if not (self.speed_applied and self.profile.get('speed_fields')):
            return
        self._speed_fields_apply(self.speed_factor)

    def revert_speed_multiplier(self):
        if not self.speed_applied:
            return
        if self.profile.get('native_multipliers'):
            try:
                self._native_mult_write('speed', 1.0)
            except Exception:
                pass
            self.speed_applied = False
            self.speed_factor = 1.0
            return
        if self.profile.get('speed_fields'):
            cfg = self.profile['speed_fields']
            fmt = cfg.get('fmt', '<i')
            for ptr, vals in getattr(self, '_speed_bases', {}).items():
                try:
                    for o, base in zip(cfg['offsets'], vals):
                        self.gm.write(ptr + o, struct.pack(fmt, base))
                except Exception:
                    pass
            self._speed_bases = {}
            self.speed_applied = False
            self.speed_factor = 1.0
            return
        MultiplierMixin.revert_speed_multiplier(self)


class StaticStateBackend(MultiplierMixin):
    """TH10 / TH11 / TH12 静态 int 状态后端。

    - 火力统一为原始整数 0～128（不是 P 单位）；
    - TH10/TH11 没有独立炸弹计数：使用符卡消耗 1.00 Power，界面中符卡控件禁用；
    - TH12 有独立残机/炸弹字段；
    - 残机/炸弹写入后调用游戏自己的 HUD 更新函数刷新图标。
    """
    def __init__(self, gm, profile):
        self.gm = gm
        self.profile = profile
        self.max_lives = int(profile.get('max_lives', 8))
        self.max_bombs = int(profile.get('max_bombs', 0))
        self.max_power = int(profile.get('max_power', 128))
        self.has_bombs = bool(profile.get('has_bombs', False))
        self.file_patched32 = False
        self.runtime32_applied = False
        self.damage_applied = False
        self.speed_applied = False
        self.damage_page = 0
        self.damage_undo = []
        self.damage_factor = 1000
        self.speed_page = 0
        self.speed_undo = []
        self.speed_factor = 1.0
        self.fire_applied = False
        self.fire_page = 0
        self.fire_undo = []
        self.fire_factor = 1.0

    def _rd(self, field):
        cfg = self.profile['fields'][field]
        return struct.unpack(cfg['fmt'], self.gm.read(
            cfg['addr'], struct.calcsize(cfg['fmt'])))[0]

    def _wr(self, field, value):
        cfg = self.profile['fields'][field]
        self.gm.write(cfg['addr'], struct.pack(cfg['fmt'], value))

    def read_state(self):
        power = int(self._rd('power'))
        lives = int(self._rd('lives'))
        bombs = int(self._rd('bombs')) if self.has_bombs else 0
        maxpower = self.max_power
        if self.profile.get('max_power_addr'):
            try:
                mp = int(self.gm.ri32(self.profile['max_power_addr']))
                if mp > 0:
                    maxpower = mp
                    self.max_power = mp
            except Exception:
                pass
        return {
            'status': 0, 'score': None,
            'power': power, 'maxpower': maxpower,
            'lives': lives, 'maxhearts': self.max_lives, 'lifefrag': 0,
            'bombs': bombs, 'bombfrag': 0, 'maxstars': self.max_bombs,
        }

    def set_power(self, value_100):
        value = max(0, min(self.max_power, int(value_100)))
        self._wr('power', value)
        self._notify('power')
        return True

    def set_lives(self, value):
        value = max(0, min(self.max_lives, int(value)))
        self._wr('lives', value)
        self._notify('lives')
        return True

    def set_bombs(self, value):
        if not self.has_bombs:
            return False
        value = max(0, min(self.max_bombs, int(value)))
        self._wr('bombs', value)
        self._notify('bombs')
        return True

    def set_power_synced(self, value_100):
        return self.set_power(value_100)

    def _notify(self, field):
        cfg = self.profile.get('hud', {}).get(field)
        if not cfg:
            return
        try:
            if field == 'power':
                count = int(self._rd('power'))
            elif field == 'lives':
                count = int(self._rd('lives'))
            else:
                count = int(self._rd('bombs'))
            frag = 0
            if cfg.get('frag'):
                frag = int(self.gm.ri32(cfg['frag']))
            if cfg['mode'] == 'eax_ecx':
                ptr = self.gm.r32(cfg['ptr'])
                if ptr:
                    self.gm.call_function_eax_ecx(cfg['fn'], eax=ptr, ecx=count)
            elif cfg['mode'] == 'edi_edx':
                ptr = self.gm.r32(cfg['ptr'])
                if ptr:
                    self.gm.call_function_edi_edx(
                        cfg['fn'], edi=ptr, edx=count, stack_args=(frag,))
            elif cfg['mode'] == 'thiscall':
                ptr = self.gm.r32(cfg['ptr'])
                if ptr:
                    self.gm.call_function(cfg['fn'], ptr, (count, frag))
            else:
                ptr = self.gm.r32(cfg['ptr'])
                if ptr:
                    self.gm.call_function(cfg['fn'], 0, (ptr, count, frag))
        except Exception:
            pass

    # ---------- 移速倍率（玩家速度字段缩放模式） ----------
    def _speed_fields_apply(self, factor):
        cfg = self.profile['speed_fields']
        factor = float(factor)
        if not (SPEED_MIN <= factor <= SPEED_MAX):
            raise ValueError(t('error.speed_range'))
        targets = speed_targets(self.gm, cfg)
        if not targets:
            raise RuntimeError(t('error.player_not_found_speed'))
        offs = cfg['offsets']
        fmt = cfg.get('fmt', '<i')
        size = struct.calcsize(fmt)
        bases = getattr(self, '_speed_bases', {}) if self.speed_applied else {}
        if not isinstance(bases, dict):
            bases = {}
        wrote = False
        for ptr in targets:
            if ptr not in bases or not any(bases[ptr]):
                cur = [struct.unpack(fmt, self.gm.read(ptr + o, size))[0]
                       for o in offs]
                if not any(cur):
                    continue
                bases[ptr] = cur
            for o, base in zip(offs, bases[ptr]):
                val = base * factor
                if fmt not in ('<f', 'f'):
                    val = int(round(val))
                self.gm.write(ptr + o, struct.pack(fmt, val))
            wrote = True
        if not wrote:
            if self.speed_applied:
                return False
            raise RuntimeError(t('error.speed_not_init'))
        self._speed_bases = bases
        self.speed_factor = factor
        self.speed_applied = True
        return True

    def _native_mult_ptr(self, cfg):
        ptr = cfg.get('base') or self.gm.r32(cfg.get('ptr', 0))
        if not ptr:
            raise RuntimeError(t('error.player_not_found_mult'))
        return ptr

    def _native_mult_write(self, field, value):
        cfg = self.profile['native_multipliers']
        self.gm.write(self._native_mult_ptr(cfg) + cfg[field + '_off'],
                      struct.pack(cfg.get('fmt', '<f'), value))

    def apply_damage_multiplier(self, factor_milli):
        if self.profile.get('native_multipliers'):
            if not (DAMAGE_MIN_MILLI <= int(factor_milli) <= DAMAGE_MAX_MILLI):
                raise ValueError(t('error.damage_range'))
            fm = int(factor_milli)
            self._native_mult_write('damage', fm / 1000.0)
            self.damage_factor = fm
            self.damage_applied = True
            return
        return MultiplierMixin.apply_damage_multiplier(self, factor_milli)

    def revert_damage_multiplier(self):
        if self.profile.get('native_multipliers'):
            if self.damage_applied:
                try:
                    self._native_mult_write('damage', 1.0)
                except Exception:
                    pass
                self.damage_applied = False
                self.damage_factor = 1000
            return
        MultiplierMixin.revert_damage_multiplier(self)

    def reapply_damage(self):
        if self.damage_applied and self.profile.get('native_multipliers'):
            try:
                self._native_mult_write('damage', self.damage_factor / 1000.0)
            except Exception:
                pass

    def apply_speed_multiplier(self, factor):
        if self.profile.get('native_multipliers'):
            factor = float(factor)
            if not (SPEED_MIN <= factor <= SPEED_MAX):
                raise ValueError(t('error.speed_range'))
            self._native_mult_write('speed', factor)
            self.speed_factor = factor
            self.speed_applied = True
            return True
        if self.profile.get('speed_fields'):
            return self._speed_fields_apply(factor)
        return MultiplierMixin.apply_speed_multiplier(self, factor)

    def reapply_speed(self):
        if self.speed_applied and self.profile.get('native_multipliers'):
            try:
                self._native_mult_write('speed', self.speed_factor)
            except Exception:
                pass
            return
        if not (self.speed_applied and self.profile.get('speed_fields')):
            return
        self._speed_fields_apply(self.speed_factor)

    def revert_speed_multiplier(self):
        if not self.speed_applied:
            return
        if self.profile.get('native_multipliers'):
            try:
                self._native_mult_write('speed', 1.0)
            except Exception:
                pass
            self.speed_applied = False
            self.speed_factor = 1.0
            return
        if self.profile.get('speed_fields'):
            cfg = self.profile['speed_fields']
            fmt = cfg.get('fmt', '<i')
            for ptr, vals in getattr(self, '_speed_bases', {}).items():
                try:
                    for o, base in zip(cfg['offsets'], vals):
                        self.gm.write(ptr + o, struct.pack(fmt, base))
                except Exception:
                    pass
            self._speed_bases = {}
            self.speed_applied = False
            self.speed_factor = 1.0
            return
        MultiplierMixin.revert_speed_multiplier(self)


# ============================ GUI ============================
BG = '#0f1218'
PANEL = '#181d27'
PANEL2 = '#222a3a'
FG = '#e8edf5'
DIM = '#8b96a8'
ACCENT = '#ff5c7a'
ACCENT_HOVER = '#ff7b93'
BLUE = '#6ea8fe'
GREEN = '#4ade80'
RED = '#f87171'
BORDER = '#2b3548'
FONT = ('Microsoft YaHei UI', 10)
FONT_B = ('Microsoft YaHei UI', 10, 'bold')
FONT_TITLE = ('Microsoft YaHei UI', 16, 'bold')
FONT_SMALL = ('Microsoft YaHei UI', 9)
FONT_LOG = ('Consolas', 9)

_FONT_FAMILIES = {
    'zh-Hans': 'Microsoft YaHei UI',
    'zh-Hant': 'Microsoft JhengHei UI',
    'ja': 'Yu Gothic UI',
    'en': 'Segoe UI',
    'ko': 'Malgun Gothic',
    'ar': 'Segoe UI',
    'fr': 'Segoe UI',
    'de': 'Segoe UI',
    'es': 'Segoe UI',
    'ru': 'Segoe UI',
    'it': 'Segoe UI',
    'id': 'Segoe UI',
    'vi': 'Segoe UI',
    'pt-BR': 'Segoe UI',
    'th': 'Leelawadee UI',
    'pl': 'Segoe UI',
    'nl': 'Segoe UI',
    'tr': 'Segoe UI',
}

_CONSOLAS_LANGS = {
    'en', 'fr', 'de', 'es', 'ru', 'it', 'id', 'vi', 'pt-BR', 'pl', 'nl', 'tr',
}

_COMPACT_FONT_LANGS = {
    'ar', 'fr', 'de', 'es', 'ru', 'it', 'id', 'vi', 'pt-BR', 'th', 'pl', 'nl', 'tr',
}


def apply_ui_fonts(lang):
    """按界面语言选用能覆盖该文字系统的系统字体。"""
    global FONT, FONT_B, FONT_TITLE, FONT_SMALL, FONT_LOG
    family = _FONT_FAMILIES.get(lang, 'Segoe UI')
    compact = lang in _COMPACT_FONT_LANGS
    FONT = (family, 9 if compact else 10)
    FONT_B = (family, 9 if compact else 10, 'bold')
    FONT_TITLE = (family, 15 if compact else 16, 'bold')
    FONT_SMALL = (family, 8 if compact else 9)
    FONT_LOG = ('Consolas', 9) if lang in _CONSOLAS_LANGS else (family, 9)


class ToggleCheck(tk.Frame):
    """大号自绘勾选框：未选=空心描边；已选=亮色实心框 + 对勾 + 高亮文字。"""

    def __init__(self, parent, text, variable, command=None, **kw):
        super().__init__(parent, bg=PANEL, bd=0, highlightthickness=0,
                         takefocus=1, cursor='hand2', **kw)
        self._var = variable
        self._text = text
        self._command = command
        self._state = 'normal'
        self._focused = False
        self._canvas = tk.Canvas(self, width=24, height=24, bg=PANEL,
                                 bd=0, highlightthickness=0)
        self._canvas.pack(side='left', padx=(0, 7), pady=1)
        self._label = tk.Label(self, text=text, bg=PANEL, fg=FG, font=FONT)
        self._label.pack(side='left')
        for w in (self, self._canvas, self._label):
            w.bind('<Button-1>', self._on_click)
        self.bind('<Key-space>', self._on_key)
        self.bind('<Return>', self._on_key)
        self.bind('<FocusIn>', self._on_focus_in)
        self.bind('<FocusOut>', self._on_focus_out)
        self._trace = self._var.trace_add('write', self._on_var_changed)
        self._redraw()

    def _on_var_changed(self, *_):
        self._redraw()

    def _redraw(self):
        selected = bool(self._var.get())
        disabled = self._state == 'disabled'
        self._canvas.delete('all')
        if disabled:
            if selected:
                fill, outline, tick, fg = '#7b4050', '#a65a6d', '#2a141b', '#b6959d'
            else:
                fill, outline, tick, fg = '#141a24', '#4d5a6d', None, '#657085'
        elif selected:
            fill, outline, tick, fg = ACCENT, '#ffd0d9', '#12131b', '#ffffff'
        else:
            outline = BLUE if self._focused else '#8fa1ba'
            fill, tick, fg = '#0f141d', None, FG
        self._canvas.create_rectangle(3, 3, 20, 20, fill=fill, outline=outline,
                                      width=2)
        if tick:
            self._canvas.create_line(7, 12, 10, 16, 17, 8, fill=tick, width=3,
                                     capstyle=tk.ROUND, joinstyle=tk.ROUND)
        self._label.configure(text=self._text, fg=fg)
        tk.Frame.configure(self, cursor='' if disabled else 'hand2')

    def _on_click(self, _event):
        self.focus_set()
        self._toggle()
        return 'break'

    def _on_key(self, _event):
        self._toggle()
        return 'break'

    def _on_focus_in(self, _event):
        self._focused = True
        self._redraw()

    def _on_focus_out(self, _event):
        self._focused = False
        self._redraw()

    def _toggle(self):
        if self._state == 'disabled':
            return
        self._var.set(not bool(self._var.get()))
        if self._command:
            self._command()

    def configure(self, cnf=None, **kw):
        if isinstance(cnf, str):
            return self.cget(cnf)
        if cnf:
            kw = dict(cnf, **kw)
        if 'variable' in kw:
            try:
                self._var.trace_remove('write', self._trace)
            except Exception:
                pass
            self._var = kw.pop('variable')
            self._trace = self._var.trace_add('write', self._on_var_changed)
        if 'state' in kw:
            self._state = 'disabled' if str(kw.pop('state')) == 'disabled' else 'normal'
        if 'text' in kw:
            self._text = kw.pop('text')
        if 'command' in kw:
            self._command = kw.pop('command')
        if kw:
            super().configure(**kw)
        self._redraw()

    config = configure

    def cget(self, key):
        if key == 'state':
            return self._state
        if key == 'text':
            return self._text
        if key == 'variable':
            return self._var
        return super().cget(key)

    def destroy(self):
        try:
            self._var.trace_remove('write', self._trace)
        except Exception:
            pass
        super().destroy()


class ScrollDropdown(tk.Frame):
    """带可滚动列表弹层的下拉选择器，用于语言等较长的选项列表。"""

    def __init__(self, parent, variable, items, command, **kw):
        super().__init__(parent, bg=PANEL2, highlightthickness=1,
                         highlightbackground=BORDER, highlightcolor=ACCENT,
                         takefocus=1, cursor='hand2', **kw)
        self._var = variable
        self._items = list(items)
        self._command = command
        self._popup = None
        self._listbox = None
        self._scrollbar = None
        self._root_bind = None
        self._open = False

        self._label = tk.Label(self, textvariable=variable, bg=PANEL2, fg=FG,
                               font=FONT, padx=8, pady=3)
        self._label.pack(side='left')
        self._arrow = tk.Label(self, text='▾', bg=PANEL2, fg=FG,
                               font=FONT, padx=4, pady=3)
        self._arrow.pack(side='left')
        for widget in (self, self._label, self._arrow):
            widget.bind('<Button-1>', self._on_button)
        self.bind('<Return>', self._on_button)
        self.bind('<space>', self._on_button)
        self.bind('<FocusIn>', self._on_focus_in)
        self.bind('<FocusOut>', self._on_focus_out)
        self.bind('<Destroy>', self._on_destroy, add='+')

    def _on_button(self, _event=None):
        self.focus_set()
        self._toggle()
        return 'break'

    def _on_focus_in(self, _event=None):
        self.configure(highlightbackground=ACCENT)

    def _on_focus_out(self, _event=None):
        self.configure(highlightbackground=BORDER)

    def _toggle(self):
        if self._open:
            self._close()
        else:
            self._open_popup()

    def _open_popup(self):
        if self._open:
            return
        top = self.winfo_toplevel()
        popup = tk.Toplevel(self)
        popup.withdraw()
        popup.overrideredirect(True)
        popup.transient(top)
        popup.configure(bg=BORDER)
        body = tk.Frame(popup, bg=PANEL2)
        body.pack(fill='both', expand=True, padx=1, pady=1)
        listbox = tk.Listbox(
            body, height=min(10, max(3, len(self._items))), width=26,
            activestyle='none', exportselection=False, selectmode='browse',
            bg=PANEL2, fg=FG, selectbackground=ACCENT,
            selectforeground='#111420', highlightthickness=0, bd=0,
            font=FONT)
        scrollbar = tk.Scrollbar(
            body, orient='vertical', command=listbox.yview, width=14,
            bd=0, highlightthickness=0, troughcolor='#0b0e14',
            bg=PANEL2, activebackground=ACCENT)
        listbox.configure(yscrollcommand=scrollbar.set)
        listbox.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        for item in self._items:
            listbox.insert('end', item)
        current = self._var.get()
        index = self._items.index(current) if current in self._items else 0
        if self._items:
            listbox.selection_set(index)
            listbox.activate(index)
            listbox.see(index)
        listbox.bind('<ButtonRelease-1>', self._on_select)
        listbox.bind('<Return>', self._on_select)
        listbox.bind('<Escape>', self._on_escape)
        listbox.bind('<Up>', lambda _e: self._move(-1))
        listbox.bind('<Down>', lambda _e: self._move(1))
        listbox.bind('<Prior>', lambda _e: self._move(-10))
        listbox.bind('<Next>', lambda _e: self._move(10))
        listbox.bind('<MouseWheel>', self._on_wheel)
        scrollbar.bind('<MouseWheel>', self._on_wheel)
        popup.bind('<Escape>', self._on_escape)
        self._popup = popup
        self._listbox = listbox
        self._scrollbar = scrollbar

        popup.update_idletasks()
        width = max(popup.winfo_reqwidth(), self.winfo_width())
        height = popup.winfo_reqheight()
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 2
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = min(max(4, x), max(4, screen_width - width - 4))
        if y + height > screen_height - 4:
            y = max(4, self.winfo_rooty() - height - 2)
        popup.geometry('%dx%d+%d+%d' % (width, height, x, y))
        popup.deiconify()
        popup.lift()
        listbox.focus_set()
        self._open = True
        self._root_bind = top.bind('<Button-1>', self._on_root_click, add='+')

    def _on_root_click(self, _event=None):
        if self._open:
            self._close()

    def _on_escape(self, _event=None):
        self._close()
        return 'break'

    def _on_select(self, _event=None):
        if not self._listbox:
            return 'break'
        selection = self._listbox.curselection()
        if not selection:
            return 'break'
        label = self._listbox.get(selection[0])
        callback = self._command
        self._var.set(label)
        self._close()
        if callback:
            callback(label)
        return 'break'

    def _move(self, delta):
        if not self._listbox or not self._items:
            return 'break'
        selected = self._listbox.curselection()
        index = selected[0] if selected else 0
        index = max(0, min(len(self._items) - 1, index + delta))
        self._listbox.selection_clear(0, 'end')
        self._listbox.selection_set(index)
        self._listbox.activate(index)
        self._listbox.see(index)
        return 'break'

    def _on_wheel(self, event):
        if self._listbox:
            steps = int(-event.delta / 120) if event.delta else 0
            if steps:
                self._listbox.yview_scroll(steps, 'units')
        return 'break'

    def _close(self):
        popup = self._popup
        self._popup = None
        self._listbox = None
        self._scrollbar = None
        self._open = False
        if self._root_bind:
            try:
                self.winfo_toplevel().unbind('<Button-1>', self._root_bind)
            except Exception:
                pass
            self._root_bind = None
        if popup is not None:
            try:
                popup.destroy()
            except Exception:
                pass

    def _on_destroy(self, event):
        if event.widget is self:
            self._close()


class TrainerApp:
    def __init__(self, root):
        self.root = root
        self.gm = None
        self.backend = None
        self.last_try = 0.0
        self.last_snap = None
        self.lock_writes = 0
        self.profile_label_var = tk.StringVar(value=PROFILES[0]['display'])
        self.language_label_var = tk.StringVar(
            value=i18n.language_name(i18n.get_language()))
        self.target_profile = PROFILES[0]

        self.power_var = tk.StringVar(value='1.00')
        self.lives_var = tk.StringVar(value='2')
        self.bombs_var = tk.StringVar(value='2')
        self.score_var = tk.StringVar(value='0')
        self.damage_factor_var = tk.StringVar(value='2.00')
        self.damage_enabled_var = tk.BooleanVar(value=False)
        self.speed_factor_var = tk.StringVar(value='2.00')
        self.speed_enabled_var = tk.BooleanVar(value=False)
        self.fire_factor_var = tk.StringVar(value='2.00')
        self.fire_enabled_var = tk.BooleanVar(value=False)
        self.lock_power_var = tk.BooleanVar(value=False)
        self.lock_lives_var = tk.BooleanVar(value=False)
        self.lock_bombs_var = tk.BooleanVar(value=False)

        self._build_ui()
        self.root.protocol('WM_DELETE_WINDOW', self.on_close)
        self.root.after(200, self.tick)

    # ---------- UI 构建 ----------
    def _label(self, parent, text, **kw):
        opts = dict(bg=PANEL, fg=FG, font=FONT)
        opts.update(kw)
        return tk.Label(parent, text=text, **opts)

    def _button(self, parent, text, command, primary=False, **kw):
        opts = dict(bg=ACCENT if primary else PANEL2,
                    fg='#111420' if primary else FG,
                    activebackground=ACCENT_HOVER if primary else '#2e3a50',
                    activeforeground='#111420' if primary else FG,
                    relief='flat', bd=0, padx=12, pady=5, cursor='hand2',
                    font=FONT_B if primary else FONT)
        opts.update(kw)
        return tk.Button(parent, text=text, command=command, **opts)

    def _entry(self, parent, var, width=9):
        e = tk.Entry(parent, textvariable=var, width=width, bg='#0d1016', fg=FG,
                     insertbackground=FG, relief='flat', justify='center',
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=ACCENT, font=FONT)
        return e

    def _section(self, parent, title, padx=12, pady=(0, 8)):
        wrap = tk.Frame(parent, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        wrap.pack(fill='x', padx=padx, pady=pady)
        tk.Label(wrap, text=title, bg=PANEL, fg=BLUE, font=FONT_B,
                 anchor='w').pack(fill='x', padx=12, pady=(8, 2))
        body = tk.Frame(wrap, bg=PANEL)
        body.pack(fill='x', padx=12, pady=(0, 10))
        return body

    def _row(self, parent, pady=4):
        f = tk.Frame(parent, bg=PANEL)
        f.pack(fill='x', pady=pady)
        return f

    def _build_ui(self):
        root = self.root
        root.title(t('app.title'))
        root.configure(bg=BG)
        root.geometry('1080x1000+20+10')
        root.minsize(980, 900)

        # Header
        head = tk.Frame(root, bg=BG)
        head.pack(fill='x', padx=16, pady=(14, 6))
        tk.Label(head, text=t('app.title'), bg=BG, fg=ACCENT,
                 font=FONT_TITLE).pack(side='left')
        self.profile_menu = tk.OptionMenu(
            head, self.profile_label_var, *[p['display'] for p in PROFILES],
            command=self.on_profile_selected)
        self.profile_menu.configure(bg=PANEL2, fg=FG, activebackground='#2e3a50',
                                    activeforeground=FG, relief='flat', bd=0,
                                    highlightthickness=0, padx=8, pady=3, font=FONT)
        self.profile_menu['menu'].configure(bg=PANEL2, fg=FG,
                                            activebackground=ACCENT, activeforeground='#111420')
        self.profile_menu.pack(side='right')
        tk.Label(head, text=t('header.target_game'), bg=BG, fg=DIM,
                 font=FONT_SMALL).pack(side='right', padx=(0, 6), pady=(6, 0))
        self.language_menu = ScrollDropdown(
            head, self.language_label_var,
            [name for _code, name in i18n.languages()],
            self.on_language_selected)
        self.language_menu.pack(side='right', padx=(0, 12))
        tk.Label(head, text=t('header.language'), bg=BG, fg=DIM,
                 font=FONT_SMALL).pack(side='right', padx=(0, 6), pady=(6, 0))

        conn = tk.Frame(root, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        conn.pack(fill='x', padx=16, pady=(2, 10))
        self.dot = tk.Label(conn, text='●', bg=PANEL, fg=RED, font=('Segoe UI', 12))
        self.dot.pack(side='left', padx=(12, 4), pady=8)
        self.conn_label = tk.Label(
            conn, text=t('status.not_connected', exe=self.target_profile['exe']),
            bg=PANEL, fg=FG, font=FONT)
        self.conn_label.pack(side='left', pady=8)
        self.connect_btn = self._button(conn, t('button.connect'), self.connect_clicked)
        self.connect_btn.pack(side='right', padx=10, pady=6)

        # Live values
        vals = tk.Frame(root, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        vals.pack(fill='x', padx=16, pady=(0, 10))
        self.val_power = tk.Label(vals, text=t('value.power_placeholder'),
                                  bg=PANEL, fg=FG, font=FONT_B)
        self.val_power.pack(side='left', padx=(12, 14), pady=9)
        self.val_lives = tk.Label(vals, text=t('value.lives_placeholder'),
                                  bg=PANEL, fg=FG, font=FONT_B)
        self.val_lives.pack(side='left', padx=(0, 14), pady=9)
        self.val_bombs = tk.Label(vals, text=t('value.bombs_placeholder'),
                                  bg=PANEL, fg=FG, font=FONT_B)
        self.val_bombs.pack(side='left', padx=(0, 14), pady=9)
        self.val_score = tk.Label(vals, text=t('value.score_placeholder'),
                                  bg=PANEL, fg=FG, font=FONT_B)
        self.val_score.pack(side='left', padx=(0, 10), pady=9)

        self.info_label = tk.Label(root, text=t('status.waiting'), bg=BG, fg=DIM,
                                   font=FONT_SMALL, anchor='w')
        self.info_label.pack(fill='x', padx=18, pady=(0, 6))

        # Two columns: left = power / score / actions, right = lives & bombs
        cols = tk.Frame(root, bg=BG)
        cols.pack(fill='x', padx=4)
        cols.grid_columnconfigure(0, weight=1)
        cols.grid_columnconfigure(1, weight=1)
        left = tk.Frame(cols, bg=BG)
        left.grid(row=0, column=0, sticky='nsew', padx=(8, 4))
        right = tk.Frame(cols, bg=BG)
        right.grid(row=0, column=1, sticky='nsew', padx=(4, 8))

        # Power (left)
        b = self._section(left, t('section.power'))
        r = self._row(b)
        self._label(r, t('label.current_power')).pack(side='left', padx=(0, 8))
        self.power_entry = self._entry(r, self.power_var, 8)
        self.power_entry.pack(side='left')
        self.power_entry.bind('<Return>', lambda e: self.do_set_power())
        self.power_unit_label = self._label(r, 'P', fg=DIM, font=FONT_SMALL)
        self.power_unit_label.pack(side='left', padx=5)
        self.btn_set_power = self._button(r, t('button.set'), self.do_set_power)
        self.btn_set_power.pack(side='right')

        self.power_hint_label = self._label(
            b, t('power.hint_sync'),
            fg=DIM, font=FONT_SMALL, anchor='w', justify='left', wraplength=470)
        self.power_hint_label.pack(anchor='w', pady=(0, 4))

        r = self._row(b)
        self.chk_lock_power = self._check(r, t('power.lock'), self.lock_power_var,
                                          t('power.lock_tip'))
        self.chk_lock_power.pack(side='left')

        # Score (left)
        b = self._section(left, t('section.score'))
        r = self._row(b)
        self._label(r, t('label.current_score')).pack(side='left', padx=(0, 8))
        self.score_entry = self._entry(r, self.score_var, 16)
        self.score_entry.pack(side='left')
        self.score_entry.bind('<Return>', lambda e: self.do_set_score())
        self.btn_set_score = self._button(r, t('button.set'), self.do_set_score)
        self.btn_set_score.pack(side='right')

        # Actions (left)
        b = self._section(left, t('section.quick_actions'))
        r = self._row(b, pady=2)
        self.btn_full = self._button(r, t('button.full'), self.do_full, primary=True)
        self.btn_full.pack(side='left')
        self.btn_stop = self._button(r, t('button.stop_locks'), self.do_stop_locks)
        self.btn_stop.pack(side='left', padx=8)
        self.full_hint = self._label(b, t('full.hint_max'), fg=DIM,
                                     font=FONT_SMALL, anchor='w', justify='left',
                                     wraplength=470)
        self.full_hint.pack(anchor='w', pady=(2, 0))

        # Lives & bombs (right)
        b = self._section(right, t('section.lives_bombs'))
        r = self._row(b, pady=2)
        self._label(r, t('label.lives')).pack(side='left', padx=(0, 8))
        self.lives_entry = self._entry(r, self.lives_var, 6)
        self.lives_entry.pack(side='left')
        self.lives_entry.bind('<Return>', lambda e: self.do_set_lives())
        self.btn_set_lives = self._button(r, t('button.set'), self.do_set_lives)
        self.btn_set_lives.pack(side='right')
        self.lives_hint = self._label(
            b, t('lives.hint', ml=MAX_LIVES),
            fg=DIM, font=FONT_SMALL, anchor='w', justify='left', wraplength=470)
        self.lives_hint.pack(anchor='w', pady=(0, 2))

        r = self._row(b)
        self._label(r, t('label.bombs')).pack(side='left', padx=(0, 8))
        self.bombs_entry = self._entry(r, self.bombs_var, 6)
        self.bombs_entry.pack(side='left')
        self.bombs_entry.bind('<Return>', lambda e: self.do_set_bombs())
        self.btn_set_bombs = self._button(r, t('button.set'), self.do_set_bombs)
        self.btn_set_bombs.pack(side='right')
        self.bombs_hint = self._label(
            b, t('bombs.hint', mb=MAX_BOMBS), fg=DIM, font=FONT_SMALL,
            anchor='w', justify='left', wraplength=470)
        self.bombs_hint.pack(anchor='w', pady=(0, 2))

        r = self._row(b, pady=(2, 0))
        self.chk_lock_lives = self._check(
            r, t('lives.lock', ml=MAX_LIVES), self.lock_lives_var,
            t('lives.lock_tip', ml=MAX_LIVES))
        self.chk_lock_lives.pack(side='left')
        r = self._row(b, pady=(0, 2))
        self.chk_lock_bombs = self._check(
            r, t('bombs.lock', mb=MAX_BOMBS), self.lock_bombs_var,
            t('bombs.lock_tip', mb=MAX_BOMBS))
        self.chk_lock_bombs.pack(side='left', padx=(18, 0))

        # Damage multiplier (right)
        b = self._section(right, t('section.multipliers'))
        r = self._row(b, pady=2)
        self._label(r, t('label.damage')).pack(side='left', padx=(0, 8))
        self.damage_entry = self._entry(r, self.damage_factor_var, 7)
        self.damage_entry.pack(side='left')
        self.damage_entry.bind('<Return>', lambda e: self.do_set_damage())
        self._label(r, t('label.times'), fg=DIM, font=FONT_SMALL).pack(side='left', padx=5)
        self.btn_set_damage = self._button(r, t('button.apply'), self.do_set_damage)
        self.btn_set_damage.pack(side='right')
        r = self._row(b, pady=0)
        self.chk_damage = self._check(
            r, t('damage.enable'), self.damage_enabled_var,
            t('damage.tip'), command=self.on_damage_toggle)
        self.chk_damage.pack(side='left')

        # Movement speed multiplier (same section, compact layout)
        r = self._row(b, pady=2)
        self._label(r, t('label.speed')).pack(side='left', padx=(0, 8))
        self.speed_entry = self._entry(r, self.speed_factor_var, 7)
        self.speed_entry.pack(side='left')
        self.speed_entry.bind('<Return>', lambda e: self.do_set_speed())
        self._label(r, t('label.times'), fg=DIM, font=FONT_SMALL).pack(side='left', padx=5)
        self.btn_set_speed = self._button(r, t('button.apply'), self.do_set_speed)
        self.btn_set_speed.pack(side='right')
        r = self._row(b, pady=0)
        self.chk_speed = self._check(
            r, t('speed.enable'), self.speed_enabled_var,
            t('speed.tip'),
            command=self.on_speed_toggle)
        self.chk_speed.pack(side='left')

        # Fire rate multiplier (main shot + options, same multiplier group)
        r = self._row(b, pady=2)
        self._label(r, t('label.fire')).pack(side='left', padx=(0, 8))
        self.fire_entry = self._entry(r, self.fire_factor_var, 7)
        self.fire_entry.pack(side='left')
        self.fire_entry.bind('<Return>', lambda e: self.do_set_fire())
        self._label(r, t('label.times'), fg=DIM, font=FONT_SMALL).pack(side='left', padx=5)
        self.btn_set_fire = self._button(r, t('button.apply'), self.do_set_fire)
        self.btn_set_fire.pack(side='right')
        r = self._row(b, pady=0)
        self.chk_fire = self._check(
            r, t('fire.enable'), self.fire_enabled_var,
            t('fire.tip'),
            command=self.on_fire_toggle)
        self.chk_fire.pack(side='left')

        # Log
        logwrap = tk.Frame(root, bg=BG)
        logwrap.pack(fill='both', expand=True, padx=16, pady=(4, 6))
        self.log_box = scrolledtext.ScrolledText(
            logwrap, height=2, bg='#0b0e14', fg='#aab6c8', insertbackground=FG,
            relief='flat', font=FONT_LOG, state='disabled', wrap='word')
        self.log_box.pack(fill='both', expand=True)

        self.footer_hint = tk.Label(
            root,
            text=t('footer.default'),
            bg=BG, fg=DIM, font=FONT_SMALL, wraplength=960, justify='left')
        self.footer_hint.pack(fill='x', padx=18, pady=(0, 10))

        self.controls = [
            self.btn_set_power, self.btn_set_lives,
            self.btn_set_bombs, self.btn_set_score, self.btn_full, self.btn_stop,
            self.chk_lock_power, self.chk_lock_lives, self.chk_lock_bombs,
            self.power_entry, self.lives_entry,
            self.bombs_entry, self.score_entry,
            self.btn_set_damage, self.damage_entry, self.chk_damage,
            self.btn_set_speed, self.speed_entry, self.chk_speed,
            self.btn_set_fire, self.fire_entry, self.chk_fire,
        ]
        self._set_controls_enabled(False)

    def _check(self, parent, text, var, tip, command=None):
        cb = ToggleCheck(parent, text, var, command=command)
        self._add_tip(cb, tip)
        return cb

    def _add_tip(self, widget, text):
        tip = tk.Toplevel(self.root)
        tip.withdraw()
        tip.overrideredirect(True)
        tip.configure(bg='#0b0e14')
        tk.Label(tip, text=text, bg='#0b0e14', fg=FG, font=FONT_SMALL,
                 padx=8, pady=4, wraplength=280, justify='left').pack()
        def enter(_):
            x = widget.winfo_rootx() + 10
            y = widget.winfo_rooty() + widget.winfo_height() + 4
            tip.geometry('+%d+%d' % (x, y))
            tip.deiconify()
        def leave(_):
            tip.withdraw()
        for w in [widget] + list(widget.winfo_children()):
            w.bind('<Enter>', enter, add='+')
            w.bind('<Leave>', leave, add='+')

    def _set_controls_enabled(self, enabled):
        state = 'normal' if enabled else 'disabled'
        for w in self.controls:
            try:
                w.configure(state=state)
            except Exception:
                pass

    def _restore_connected_ui(self):
        """语言切换后重建界面时，恢复已连接状态的外观和控件状态。"""
        profile = self.target_profile
        pid = self.gm.pid if self.gm else 0
        self.dot.configure(fg=GREEN)
        self.conn_label.configure(
            text=t('status.connected_pid', exe=profile['exe'], pid=pid,
                   game=profile['display']))
        self.root.title(t('app.window_title', game=profile['display']))
        damage_applied = bool(getattr(self.backend, 'damage_applied', False))
        speed_applied = bool(getattr(self.backend, 'speed_applied', False))
        fire_applied = bool(getattr(self.backend, 'fire_applied', False))
        self.damage_enabled_var.set(damage_applied)
        self.speed_enabled_var.set(speed_applied)
        self.fire_enabled_var.set(fire_applied)
        if damage_applied:
            self.chk_damage.configure(
                text=t('damage.enabled', factor=self.backend.damage_factor / 1000.0))
        else:
            self.chk_damage.configure(text=t('damage.enable'))
        if speed_applied:
            self.chk_speed.configure(
                text=t('speed.enabled', factor=self.backend.speed_factor))
        else:
            self.chk_speed.configure(text=t('speed.enable'))
        if fire_applied:
            self.chk_fire.configure(
                text=t('fire.enabled', factor=self.backend.fire_factor))
        else:
            self.chk_fire.configure(text=t('fire.enable'))
        self._set_controls_enabled(True)
        if profile['kind'] != 'th20':
            for w in (self.btn_set_score, self.score_entry):
                try:
                    w.configure(state='disabled')
                except Exception:
                    pass
            has_damage = bool(profile.get('damage') or profile.get('native_multipliers'))
            has_speed = bool(profile.get('speed_sites') or profile.get('speed_fields')
                             or profile.get('native_multipliers'))
            has_fire = bool(profile.get('fire_rate'))
            if not has_damage:
                for w in (self.btn_set_damage, self.damage_entry, self.chk_damage):
                    try:
                        w.configure(state='disabled')
                    except Exception:
                        pass
            if not has_speed:
                for w in (self.btn_set_speed, self.speed_entry, self.chk_speed):
                    try:
                        w.configure(state='disabled')
                    except Exception:
                        pass
            if not has_fire:
                for w in (self.btn_set_fire, self.fire_entry, self.chk_fire):
                    try:
                        w.configure(state='disabled')
                    except Exception:
                        pass
        self._update_resource_labels()
        self.refresh_snapshot()

    def _retranslate_ui(self):
        """重建界面以应用新语言，保留游戏连接、已启用补丁和可见日志。"""
        try:
            log_text = self.log_box.get('1.0', 'end-1c')
            geometry = self.root.geometry()
        except Exception:
            log_text, geometry = '', None
        for child in list(self.root.winfo_children()):
            try:
                child.destroy()
            except Exception:
                pass
        self._build_ui()
        if geometry:
            try:
                self.root.geometry(geometry)
            except Exception:
                pass
        if log_text:
            self.log_box.configure(state='normal')
            self.log_box.insert('end', log_text + ('' if log_text.endswith('\n') else '\n'))
            self.log_box.see('end')
            self.log_box.configure(state='disabled')
        if self.backend:
            self._restore_connected_ui()
        else:
            self.conn_label.configure(
                text=t('status.not_connected', exe=self.target_profile['exe']))
            self.root.title(t('app.title'))
            self.damage_enabled_var.set(False)
            self.speed_enabled_var.set(False)
            self.fire_enabled_var.set(False)
            self.chk_damage.configure(text=t('damage.enable'))
            self.chk_speed.configure(text=t('speed.enable'))
            self.chk_fire.configure(text=t('fire.enable'))
            self._update_resource_labels()

    def on_language_selected(self, label):
        code = i18n.code_for_name(label)
        if not code or code == i18n.get_language():
            return
        i18n.set_language(code, save=True)
        apply_ui_fonts(code)
        refresh_profile_display_names()
        self.language_label_var.set(i18n.language_name(code))
        self.profile_label_var.set(self.target_profile['display'])
        # 避免在语言选择弹层的回调仍在执行时销毁它自己。
        self.root.after(50, self._retranslate_ui)

    # ---------- 日志 ----------
    def log(self, msg):
        line = '[%s] %s' % (datetime.now().strftime('%H:%M:%S'), msg)
        self.log_box.configure(state='normal')
        self.log_box.insert('end', line + '\n')
        # 只保留最近 300 行
        if int(self.log_box.index('end-1c').split('.')[0]) > 300:
            self.log_box.delete('1.0', '100.0')
        self.log_box.see('end')
        self.log_box.configure(state='disabled')

    # ---------- 连接 ----------
    def try_attach(self):
        profile = self.target_profile
        pid = find_game_pid(profile['exe'])
        if not pid:
            return False
        gm = GameMemory(pid, profile['exe'], profile['anchor_rva'],
                        profile['anchor_bytes'])
        try:
            if profile['kind'] == 'th20':
                backend = Backend(gm, profile)
            elif profile['kind'] in ('th06', 'th07', 'th08'):
                backend = TH08Backend(gm, profile)
            elif profile['kind'] in ('th10', 'th11', 'th12', 'th13', 'th14', 'th17'):
                backend = StaticStateBackend(gm, profile)
            else:
                backend = LegacyBackend(gm, profile)
        except Exception:
            gm.close()
            raise
        self.gm = gm
        self.backend = backend
        self.dot.configure(fg=GREEN)
        self.conn_label.configure(
            text=t('status.connected_pid', exe=profile['exe'], pid=pid,
                   game=profile['display']))
        self.log(t('status.connected_log', exe=profile['exe'],
                   game=profile['display'], pid=pid))
        self.root.title(t('app.window_title', game=profile['display']))
        self.damage_enabled_var.set(False)
        self.chk_damage.configure(text=t('damage.enable'), state='normal')
        self.damage_factor_var.set('2.00')
        self.speed_enabled_var.set(False)
        self.chk_speed.configure(text=t('speed.enable'), state='normal')
        self.speed_factor_var.set('2.00')
        self.fire_enabled_var.set(False)
        self.chk_fire.configure(text=t('fire.enable'), state='normal')
        self.fire_factor_var.set('2.00')
        self._set_controls_enabled(True)
        if profile['kind'] != 'th20':
            for w in (self.btn_set_score, self.score_entry):
                try:
                    w.configure(state='disabled')
                except Exception:
                    pass
        if profile['kind'] != 'th20':
            has_damage = bool(profile.get('damage') or profile.get('native_multipliers'))
            has_speed = bool(profile.get('speed_sites') or profile.get('speed_fields')
                             or profile.get('native_multipliers'))
            has_fire = bool(profile.get('fire_rate'))
            if not has_damage:
                for w in (self.btn_set_damage, self.damage_entry, self.chk_damage):
                    try:
                        w.configure(state='disabled')
                    except Exception:
                        pass
            if not has_speed:
                for w in (self.btn_set_speed, self.speed_entry, self.chk_speed):
                    try:
                        w.configure(state='disabled')
                    except Exception:
                        pass
            if not has_fire:
                for w in (self.btn_set_fire, self.fire_entry, self.chk_fire):
                    try:
                        w.configure(state='disabled')
                    except Exception:
                        pass
        self._update_resource_labels()
        self.last_snap = None
        return True

    def detach(self):
        if self.backend:
            for attr, method in (('fire_applied', 'revert_fire_rate_multiplier'),
                                 ('speed_applied', 'revert_speed_multiplier'),
                                 ('damage_applied', 'revert_damage_multiplier'),
                                 ('runtime32_applied', 'revert_runtime32')):
                try:
                    if getattr(self.backend, attr, False):
                        getattr(self.backend, method)()
                except Exception:
                    pass
        if self.gm:
            try:
                self.gm.close()
            except Exception:
                pass
        self.gm = None
        self.backend = None
        self.last_snap = None
        self.dot.configure(fg=RED)
        self.conn_label.configure(
            text=t('status.not_connected_game', exe=self.target_profile['exe'],
                   game=self.target_profile['display']))
        self.root.title(t('app.title'))
        self.damage_enabled_var.set(False)
        self.chk_damage.configure(text=t('damage.enable'), state='normal')
        self.speed_enabled_var.set(False)
        self.chk_speed.configure(text=t('speed.enable'), state='normal')
        self._set_controls_enabled(False)
        self._update_resource_labels()

    def _update_resource_labels(self):
        if self.backend:
            ml, mb = self.backend.max_lives, self.backend.max_bombs
        elif self.target_profile['kind'] in (
                'legacy', 'th06', 'th07', 'th08', 'th10', 'th11', 'th12',
                'th13', 'th14', 'th17'):
            ml = int(self.target_profile.get('max_lives', 7))
            mb = int(self.target_profile.get('max_bombs', 7))
        else:
            ml, mb = MAX_LIVES, MAX_BOMBS
        self.lives_hint.configure(
            text=t('lives.hint', ml=ml))
        self.chk_lock_lives.configure(text=t('lives.lock', ml=ml))
        has_bombs = bool(self.target_profile.get('has_bombs', True))
        if has_bombs:
            self.bombs_hint.configure(
                text=t('bombs.hint', mb=mb))
            self.chk_lock_bombs.configure(text=t('bombs.lock', mb=mb))
        else:
            self.lock_bombs_var.set(False)
            self.bombs_var.set('')
            self.bombs_hint.configure(
                text=t('bombs.none_hint'))
            self.chk_lock_bombs.configure(text=t('bombs.none_check'))
            for w in (self.bombs_entry, self.btn_set_bombs, self.chk_lock_bombs):
                try:
                    w.configure(state='disabled')
                except Exception:
                    pass
        if self.target_profile['kind'] in ('th06', 'th07', 'th08'):
            mp = int(self.target_profile.get('max_power', 128))
            self.full_hint.configure(
                text=t('full.hint_early', mp=mp, ml=ml, mb=mb))
            self.footer_hint.configure(
                text=t('footer.early_float', game=self.target_profile['display']))
            self.power_unit_label.configure(text='/ %d' % mp)
            self.power_hint_label.configure(
                text=t('power.hint_early_native', mp=mp))
            self.power_var.set(str(mp))
        elif self.target_profile['kind'] in ('th10', 'th11', 'th12'):
            mp = int(self.target_profile.get('max_power', 128))
            if has_bombs:
                self.full_hint.configure(
                    text=t('full.hint_int', mp=mp, ml=ml, mb=mb))
                self.footer_hint.configure(
                    text=t('footer.int_power', game=self.target_profile['display'], mp=mp))
            else:
                self.full_hint.configure(
                    text=t('full.hint_no_bombs', mp=mp, ml=ml))
                self.footer_hint.configure(
                    text=t('footer.no_bombs', game=self.target_profile['display'], mp=mp))
            self.power_unit_label.configure(text='/ %d' % mp)
            self.power_hint_label.configure(
                text=t('power.hint_static', mp=mp))
            self.power_var.set(str(mp))
        elif self.target_profile['kind'] in ('th13', 'th14', 'th17'):
            self.power_unit_label.configure(text='P')
            self.power_hint_label.configure(
                text=t('power.hint_single'))
            self.power_var.set('4.00')
            self.full_hint.configure(
                text=t('full.hint_current', ml=ml, mb=mb))
            mult_note = (t('footer.th17_note')
                         if self.target_profile['kind'] == 'th17' else '')
            self.footer_hint.configure(
                text=t('footer.static_p', game=self.target_profile['display'],
                       mult_note=mult_note))
        elif self.target_profile['kind'] == 'legacy':
            self.power_unit_label.configure(text='P')
            self.power_hint_label.configure(
                text=t('power.hint_sync'))
            self.power_var.set('1.00')
            self.full_hint.configure(
                text=t('full.hint_current', ml=ml, mb=mb))
            self.footer_hint.configure(
                text=t('footer.legacy'))
        else:
            self.power_unit_label.configure(text='P')
            self.power_hint_label.configure(
                text=t('power.hint_sync'))
            self.power_var.set('1.00')
            self.full_hint.configure(text=t('full.hint_max'))
            self.footer_hint.configure(
                text=t('footer.default'))

    def on_profile_selected(self, label):
        profile = PROFILE_BY_LABEL.get(label)
        if not profile:
            return
        if self.gm:
            self.detach()
        self.target_profile = profile
        self.profile_label_var.set(label)
        self.last_try = 0.0
        self._update_resource_labels()
        self.log(t('status.profile_switched', game=profile['display'], exe=profile['exe']))
        try:
            if self.try_attach():
                self.refresh_snapshot()
            else:
                self.log(t('status.no_game_detected', exe=profile['exe']))
        except Exception as e:
            self.log(t('status.attach_failed', error=e))

    def connect_clicked(self):
        if self.gm:
            self.log(t('status.already_connected'))
            return
        try:
            if self.try_attach():
                self.refresh_snapshot()
            else:
                self.log(t('status.no_running_game', exe=self.target_profile['exe']))
        except Exception as e:
            self.log(t('status.connect_failed', error=e))

    # ---------- 刷新 / 锁定 ----------
    def refresh_snapshot(self):
        if not self.backend:
            return None
        try:
            snap = self.backend.read_state()
        except Exception:
            return None
        self.last_snap = snap
        shown_max = min(snap['maxpower'], ORIGINAL_MAX_POWER)
        if self.target_profile['kind'] in ('th06', 'th07', 'th08', 'th10', 'th11', 'th12'):
            self.val_power.configure(
                text=t('value.power', cur=snap['power'], max=snap['maxpower']))
        else:
            self.val_power.configure(
                text=t('value.power_p', cur=snap['power'] / 100.0, max=shown_max / 100.0))
        self.val_lives.configure(text=t('value.lives', n=snap['lives']))
        self.val_bombs.configure(text=t('value.bombs', n=snap['bombs']))
        if snap.get('score') is None:
            self.val_score.configure(text=t('value.score_none'))
        else:
            self.val_score.configure(text=t('value.score', n=snap['score']))
        if self.target_profile['kind'] in ('th06', 'th07', 'th08'):
            self.info_label.configure(
                text=t('info.lives_bombs_early', ml=self.backend.max_lives,
                       mb=self.backend.max_bombs))
        elif self.target_profile['kind'] in ('th10', 'th11', 'th12'):
            if self.backend.has_bombs:
                self.info_label.configure(
                    text=t('info.lives_bombs_static', ml=self.backend.max_lives,
                           mb=self.backend.max_bombs))
            else:
                self.info_label.configure(
                    text=t('info.lives_no_bombs', ml=self.backend.max_lives))
        elif self.target_profile['kind'] in ('th13', 'th14', 'th17'):
            self.info_label.configure(
                text=t('info.lives_bombs_static', ml=self.backend.max_lives,
                       mb=self.backend.max_bombs))
        elif self.target_profile['kind'] == 'legacy':
            self.info_label.configure(
                text=t('info.ships_rebuild',
                       n=min(4, max(0, snap['power'] // 100)),
                       ml=self.backend.max_lives, mb=self.backend.max_bombs))
        else:
            self.info_label.configure(
                text=t('info.ships_fragments', n=min(4, max(0, snap['power'] // 100)),
                       lf=snap['lifefrag'], bf=snap['bombfrag'],
                       maxp=shown_max / 100.0))
        return snap

    def tick(self):
        try:
            if self.gm is None:
                now = time.time()
                if now - self.last_try > 1.0:
                    self.last_try = now
                    try:
                        self.try_attach()
                    except Exception:
                        pass
            else:
                if not self.gm.alive():
                    self.log(t('status.game_exited'))
                    self.detach()
                else:
                    snap = self.refresh_snapshot()
                    if snap:
                        self.apply_locks(snap)
                    if getattr(self.backend, 'speed_applied', False) and hasattr(
                            self.backend, 'reapply_speed'):
                        try:
                            self.backend.reapply_speed()
                        except Exception:
                            pass
                    if getattr(self.backend, 'damage_applied', False) and hasattr(
                            self.backend, 'reapply_damage'):
                        try:
                            self.backend.reapply_damage()
                        except Exception:
                            pass
        except Exception as e:
            self.log(t('status.refresh_error', error=e))
            self.detach()
        self.root.after(100, self.tick)

    def apply_locks(self, snap):
        b = self.backend
        try:
            if self.lock_power_var.get() and snap['maxpower'] > 0:
                # 火力档位同时决定子机数量；只允许原作安全的 0～4.00P（最多 4 台）。
                target = min(snap['maxpower'], ORIGINAL_MAX_POWER)
                if snap['power'] != target:
                    b.set_power(target)
            if self.lock_lives_var.get() and snap['lives'] != b.max_lives:
                b.set_lives(b.max_lives)
            if self.lock_bombs_var.get() and snap['bombs'] != b.max_bombs:
                b.set_bombs(b.max_bombs)
        except Exception as e:
            self.log(t('status.lock_write_failed', error=e))

    # ---------- 用户操作 ----------
    def _parse_power(self):
        if self.target_profile['kind'] in ('th06', 'th07', 'th08', 'th10', 'th11', 'th12'):
            try:
                v = float(self.power_var.get().strip())
            except Exception:
                raise ValueError(t('parse.power_int'))
            mp = self.backend.max_power if self.backend else int(
                self.target_profile.get('max_power', 128))
            if not (0 <= v <= mp) or abs(v - round(v)) > 1e-6:
                raise ValueError(t('parse.power_int_range', hi=mp))
            return int(round(v))
        try:
            v = float(self.power_var.get().strip())
        except Exception:
            raise ValueError(t('parse.power_float'))
        if not (0 <= v <= ORIGINAL_MAX_POWER / 100.0):
            raise ValueError(t('parse.power_float_range'))
        return int(round(v * 100))

    def _parse_int(self, var, name, lo, hi):
        try:
            v = int(str(var.get()).strip())
        except Exception:
            raise ValueError(t('parse.format', name=name))
        if not (lo <= v <= hi):
            raise ValueError(t('parse.range', name=name, lo=lo, hi=hi))
        return v

    def _parse_damage_factor(self):
        try:
            v = float(self.damage_factor_var.get().strip())
        except Exception:
            raise ValueError(t('parse.damage_format'))
        if not (0.10 <= v <= 100.00):
            raise ValueError(t('parse.damage_range'))
        return int(round(v * 1000))

    def _parse_speed_factor(self):
        try:
            v = float(self.speed_factor_var.get().strip())
        except Exception:
            raise ValueError(t('parse.speed_format'))
        if not (SPEED_MIN <= v <= SPEED_MAX):
            raise ValueError(t('parse.speed_range'))
        return v

    def _parse_fire_factor(self):
        try:
            v = float(self.fire_factor_var.get().strip())
        except Exception:
            raise ValueError(t('parse.fire_format'))
        if not (FIRE_RATE_MIN <= v <= FIRE_RATE_MAX):
            raise ValueError(t('parse.fire_range'))
        return v

    def _need(self):
        if not self.backend:
            raise ValueError(t('error.not_connected'))
        if not self.refresh_snapshot():
            raise ValueError(t('status.game_state_not_ready'))

    def do_set_power(self):
        try:
            self._need()
            val = self._parse_power()
            if self.target_profile['kind'] in ('th06', 'th07', 'th08', 'th10', 'th11', 'th12'):
                self.backend.set_power(val)
                self.log(t('do.power_int', value=val, max=self.last_snap['maxpower']))
                self.refresh_snapshot()
                return
            if self.target_profile['kind'] in ('th13', 'th14', 'th17'):
                maxp = min(self.last_snap['maxpower'], ORIGINAL_MAX_POWER)
                if val > maxp:
                    raise ValueError(t('do.power_max', max=maxp / 100.0))
                self.backend.set_power(val)
                self.log(t('do.power_p', value=val / 100.0, max=maxp / 100.0))
                self.refresh_snapshot()
                return
            maxp = min(self.last_snap['maxpower'], ORIGINAL_MAX_POWER)
            if val > maxp:
                raise ValueError(t('do.power_max', max=maxp / 100.0))
            synced = self.backend.set_power(val)
            if synced:
                self.log(t('do.power_p_options', value=val / 100.0,
                           n=min(4, val // 100)))
            else:
                self.log(t('do.power_p_no_state', value=val / 100.0))
            self.refresh_snapshot()
        except Exception as e:
            self.log(t('do.power_fail', error=e))

    def do_set_lives(self):
        try:
            self._need()
            v = self._parse_int(self.lives_var, t('label.lives_short'), 0,
                                self.backend.max_lives)
            self.backend.set_lives(v)
            self.log(t('do.lives_log', value=v))
            self.refresh_snapshot()
        except Exception as e:
            self.log(t('do.lives_fail', error=e))

    def do_set_bombs(self):
        try:
            self._need()
            v = self._parse_int(self.bombs_var, t('label.bombs_short'), 0,
                                self.backend.max_bombs)
            self.backend.set_bombs(v)
            self.log(t('do.bombs_log', value=v))
            self.refresh_snapshot()
        except Exception as e:
            self.log(t('do.bombs_fail', error=e))

    def do_set_score(self):
        try:
            self._need()
            v = self._parse_int(self.score_var, t('label.score_short'), 0, 10 ** 15)
            self.backend.set_score(v)
            self.log(t('do.score_log', value=v))
            self.refresh_snapshot()
        except Exception as e:
            self.log(t('do.score_fail', error=e))

    def do_set_damage(self):
        try:
            if not self.backend:
                raise ValueError(t('error.not_connected'))
            factor = self._parse_damage_factor()
            self.damage_factor_var.set('%.2f' % (factor / 1000.0))
            if factor == 1000:
                if self.backend.damage_applied:
                    self.backend.revert_damage_multiplier()
                self.damage_enabled_var.set(False)
                self.chk_damage.configure(text=t('damage.enable'))
                self.log(t('damage.log_off'))
            else:
                self.backend.apply_damage_multiplier(factor)
                self.damage_enabled_var.set(True)
                self.chk_damage.configure(
                    text=t('damage.enabled', factor=factor / 1000.0))
                self.log(t('damage.log_set', factor=factor / 1000.0))
            self.refresh_snapshot()
        except Exception as e:
            self.log(t('damage.log_fail', error=e))

    def do_set_speed(self):
        try:
            if not self.backend:
                raise ValueError(t('error.not_connected'))
            factor = self._parse_speed_factor()
            self.speed_factor_var.set('%.2f' % factor)
            if abs(factor - 1.0) < 1e-9:
                if self.backend.speed_applied:
                    self.backend.revert_speed_multiplier()
                self.speed_enabled_var.set(False)
                self.chk_speed.configure(text=t('speed.enable'))
                self.log(t('speed.log_off'))
            else:
                self.backend.apply_speed_multiplier(factor)
                self.speed_enabled_var.set(True)
                self.chk_speed.configure(
                    text=t('speed.enabled', factor=factor))
                self.log(t('speed.log_set', factor=factor))
            self.refresh_snapshot()
        except Exception as e:
            self.log(t('speed.log_fail', error=e))

    def do_set_fire(self):
        try:
            if not self.backend:
                raise ValueError(t('error.not_connected'))
            factor = self._parse_fire_factor()
            self.fire_factor_var.set('%.2f' % factor)
            if abs(factor - 1.0) < 1e-9:
                if self.backend.fire_applied:
                    self.backend.revert_fire_rate_multiplier()
                self.fire_enabled_var.set(False)
                self.chk_fire.configure(text=t('fire.enable'))
                self.log(t('fire.log_off'))
            else:
                self.backend.apply_fire_rate_multiplier(factor)
                self.fire_enabled_var.set(True)
                self.chk_fire.configure(
                    text=t('fire.enabled', factor=factor))
                self.log(t('fire.log_set', factor=factor))
            self.refresh_snapshot()
        except Exception as e:
            self.log(t('fire.log_fail', error=e))

    def do_full(self):
        try:
            self._need()
            snap = self.last_snap
            power_target = min(snap['maxpower'], ORIGINAL_MAX_POWER)
            self.backend.set_power(power_target)
            self.backend.set_lives(self.backend.max_lives)
            self.backend.set_bombs(self.backend.max_bombs)
            self.log(t('full.log', power=power_target / 100.0,
                       lives=self.backend.max_lives, bombs=self.backend.max_bombs))
            self.refresh_snapshot()
        except Exception as e:
            self.log(t('full.failed', error=e))

    def do_stop_locks(self):
        self.lock_power_var.set(False)
        self.lock_lives_var.set(False)
        self.lock_bombs_var.set(False)
        self.log(t('locks.stopped'))

    def on_damage_toggle(self):
        if not self.backend:
            self.damage_enabled_var.set(False)
            return
        try:
            if self.damage_enabled_var.get():
                factor = self._parse_damage_factor()
                if factor == 1000:
                    self.damage_enabled_var.set(False)
                    self.chk_damage.configure(text=t('damage.enable'))
                    self.log(t('damage.log_same'))
                    return
                self.damage_factor_var.set('%.2f' % (factor / 1000.0))
                self.backend.apply_damage_multiplier(factor)
                self.chk_damage.configure(
                    text=t('damage.enabled', factor=factor / 1000.0))
                self.log(t('damage.log_on', factor=factor / 1000.0))
            else:
                self.backend.revert_damage_multiplier()
                self.chk_damage.configure(text=t('damage.enable'))
                self.log(t('damage.log_off_toggle'))
            self.refresh_snapshot()
        except Exception as e:
            applied = bool(self.backend.damage_applied)
            self.damage_enabled_var.set(applied)
            if applied:
                self.chk_damage.configure(
                    text=t('damage.enabled', factor=self.backend.damage_factor / 1000.0))
            else:
                self.chk_damage.configure(text=t('damage.enable'))
            self.log(t('damage.toggle_fail', error=e))

    def on_speed_toggle(self):
        if not self.backend:
            self.speed_enabled_var.set(False)
            return
        try:
            if self.speed_enabled_var.get():
                factor = self._parse_speed_factor()
                if abs(factor - 1.0) < 1e-9:
                    self.speed_enabled_var.set(False)
                    self.chk_speed.configure(text=t('speed.enable'))
                    self.log(t('speed.log_same'))
                    return
                self.speed_factor_var.set('%.2f' % factor)
                self.backend.apply_speed_multiplier(factor)
                self.chk_speed.configure(
                    text=t('speed.enabled', factor=factor))
                self.log(t('speed.log_on', factor=factor))
            else:
                self.backend.revert_speed_multiplier()
                self.chk_speed.configure(text=t('speed.enable'))
                self.log(t('speed.log_off_toggle'))
            self.refresh_snapshot()
        except Exception as e:
            applied = bool(self.backend.speed_applied)
            self.speed_enabled_var.set(applied)
            if applied:
                self.chk_speed.configure(
                    text=t('speed.enabled', factor=self.backend.speed_factor))
            else:
                self.chk_speed.configure(text=t('speed.enable'))
            self.log(t('speed.toggle_fail', error=e))

    def on_fire_toggle(self):
        if not self.backend:
            self.fire_enabled_var.set(False)
            return
        try:
            if self.fire_enabled_var.get():
                factor = self._parse_fire_factor()
                if abs(factor - 1.0) < 1e-9:
                    self.fire_enabled_var.set(False)
                    self.chk_fire.configure(text=t('fire.enable'))
                    self.log(t('fire.log_same'))
                    return
                self.fire_factor_var.set('%.2f' % factor)
                self.backend.apply_fire_rate_multiplier(factor)
                self.chk_fire.configure(
                    text=t('fire.enabled', factor=factor))
                self.log(t('fire.log_on', factor=factor))
            else:
                self.backend.revert_fire_rate_multiplier()
                self.chk_fire.configure(text=t('fire.enable'))
                self.log(t('fire.log_off_toggle'))
            self.refresh_snapshot()
        except Exception as e:
            applied = bool(self.backend.fire_applied)
            self.fire_enabled_var.set(applied)
            if applied:
                self.chk_fire.configure(
                    text=t('fire.enabled', factor=self.backend.fire_factor))
            else:
                self.chk_fire.configure(text=t('fire.enable'))
            self.log(t('fire.toggle_fail', error=e))

    def on_close(self):
        try:
            if self.backend and self.backend.fire_applied:
                self.backend.revert_fire_rate_multiplier()
        except Exception:
            pass
        try:
            if self.backend and self.backend.speed_applied:
                self.backend.revert_speed_multiplier()
        except Exception:
            pass
        try:
            if self.backend and self.backend.damage_applied:
                self.backend.revert_damage_multiplier()
        except Exception:
            pass
        try:
            if self.backend and self.backend.runtime32_applied:
                self.backend.revert_runtime32()
        except Exception:
            pass
        if self.gm:
            self.gm.close()
        self.root.destroy()


APP_ICON_REL = os.path.join('assets', 'app.ico')


def resource_path(relative):
    """定位源码目录或 PyInstaller 解包目录中的构建资源。"""
    if getattr(sys, 'frozen', False):
        base = getattr(sys, '_MEIPASS', None)
        if base:
            return os.path.join(base, relative)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative)


def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    args = [a.lower() for a in sys.argv[1:]]
    # 可选：--lang en / --game th15；语言也可在界面右上角切换并自动保存。
    lang_arg = None
    if '--lang' in args:
        idx = args.index('--lang')
        if idx + 1 < len(args):
            lang_arg = args[idx + 1]
    lang = i18n.init(lang_arg)
    if lang_arg:
        i18n.save_language_preference(lang)
    apply_ui_fonts(lang)
    refresh_profile_display_names()
    root = tk.Tk()
    try:
        root.iconbitmap(resource_path(APP_ICON_REL))
    except Exception:
        pass
    app = TrainerApp(root)
    if '--game' in args:
        idx = args.index('--game')
        if idx + 1 < len(args):
            wanted = args[idx + 1]
            profile = next((p for p in PROFILES
                            if p['id'] == wanted or p['display'].lower() == wanted), None)
            if profile:
                root.after(200, lambda label=profile['display']:
                           app.on_profile_selected(label))
    root.mainloop()


if __name__ == '__main__':
    main()
