#!/usr/bin/env python3
# 把 Packages 里五花八门的 Section 统一成中文大类。
# 按包名/名称/描述关键词规则分类，新包进源也会自动归类；规则顺序即优先级。
import re, collections

# 明确的越狱基础件/依赖库（按包标识）
DEPENDENCY_IDS = {
    'ellekit', 'org.coolstar.libhooker', 'org.coolstar.libhooker-configurator',
    'preferenceloader', 'ws.hbang.common', 'dev.theos.orion14',
    'com.opa334.ccsupport', 'com.opa334.altlist', 'com.opa334.libsandy',
    'com.opa334.libundirect', 'rootless-compat', 'oldabi', 'libflex',
    'com.mrgcgamer.libgcuniversal', 'com.roothide.patchloader',
    'cn.zqbb.inject.manager', 'com.roothide.patcher', 'org.coolstar.sileo',
    'ai.akemi.appsyncunified', 'com.opa334.trollstorehelper',
    'dopamine-basebin-link', 'unzip', 'com.nan.dpkg-fill',
    'com.roothide.lockdowns', 'cz.kolbi.appenumguard',
    'com.icraze.boringsslcertfix', 'com.icraze.mobilebackupfix',
    'com.crctdd.choicy-patch', 'com.sini.fixset', 'com.nan.fix-filza-path',
    'com.nan.realitytmp', 'com.nan.miic', 'com.huayuarc.zombiereaper',
}


# 自用插件：用户截图里已安装的 128 个包（按标识），未安装的不进自用
SELF_IDS = {
    'com.icraze.alarmsearch', 'com.lenglengyu.ghallownetwork', 'com.opa334.altlist',
    'com.developlab.animationspeed', 'com.zero.appstoread', 'com.fouadraheb.appdata',
    'com.p2kdev.applock', 'com.crctdd.autocopyverify', 'com.tsangbaby.autoscroll',
    'cn.llld.avphotos', 'awej', 'daniel.batman',
    'com.a0.resumerecafterflip', 'com.opa334.ccsupport', 'ws.hbang.common',
    'im.mjh.chatgptencorefix.roothide', 'com.clean.app', 'cn.dao.relaxin.cocoatop',
    'com.evgeniy558.controlcenter18', 'com.icraze.darkpods', 'com.crctdd.disablecallpop',
    'com.crctdd.disablecarrierpop', 'com.dynamicx.tweak', 'com.nan.enableccmutemodule',
    'com.dvntm.fbos', 'com.mlgm.filzacrack', 'com.mlgm.filzapatch',
    'com.tigisoftware.filza64bit', 'com.doimty.fixrepairsystempower', 'com.crctdd.fix-shellx',
    'com.folder4', 'com.daodao.goodwifi', 'com.gtok.roothide',
    'com.wkk.hideserialnumber', 'github.poqw312.icleanerpro', 'com.dao.infuseplus',
    'com.iosdump.jumpselect', 'com.sini921.kayokolite', 'com.w3ltyyy.lead',
    'oldabi', 'wiki.qaq.lenslock', 'com.mrgcgamer.libgcuniversal',
    'org.coolstar.libhooker', 'com.opa334.libsandy', 'com.sini921.lockscreenhelper',
    'com.wkk.magicsms', 'com.chargelimiter.mod', 'com.dao.neofreebird.bht',
    'com.daodao.nocshare', 'com.brend0n.nopassafterrespringsafe', 'com.icraze.nosettingsads',
    'com.roothide.patchloader', 'com.curtin.pkc', 'com.sini.powersettings',
    'preferenceloader', 'com.doimty.promotion', 'com.sini921.pscamera',
    'com.mlgm.pulloverx', 'com.crctdd.pyvideo', 'com.ning.qqencryption',
    'local.qqallinone.control', 'com.sini921.quickpowerbutton', 'lilliana.reverie',
    'cn.zqbb.inject.manager', 'com.roothide.patcher', 'rootless-compat',
    'com.dao.ryukgram', 'com.safarix.zh-hans', 'com.0xkuj.safarix',
    'com.sini.senri', 'com.senrizh.cn', 'com.dao.settingsrevamp',
    'com.shepgoba.settingswidgets', 'com.iosdump.shellx', 'org.coolstar.sileo',
    'com.wkk.ceshi', 'com.switchdata', 'com.huayuarc.sneakycam',
    'com.spark.snowboard', 'cn.octoforce.squidextender', 'cn.octoforce.squidgesturepro',
    'com.tsangbaby.stayput', 'com.tsangbaby.storeid', 'com.storeswitcher.appstore',
    'com.sini.swipeselection', 'com.tsangbaby.tgglassoff', 'com.dengbai.tgassistant',
    'com.sharehotspotvpn.tweak', 'com.huami.WCPulse', 'com.huayuarc.wifipro',
    'com.dao.ytkace', 'com.wkk.zaire', 'com.lenglengyu.passbyccs',
    'com.tencent.themebox', 'com.love.betterccbrightness', 'com.nathan.internalstoragesettings',
    'com.unknown.notesreadonly', 'com.autolockschedule', 'com.25mao.leftpan',
    'com.custom.pro.donk', 'aweme.x', 'com.sini.vitreux',
    'com.xybp888.perfectdynamiclsland.roothide', 'com.ixdzs.bzhelper', 'com.custom.ctclient.donk',
    'com.sini.qpbatteryglass', 'com.xybp888.callassist16.dopamine.roothide', 'com.kalert.tweak',
    'fanqiefn.roothide', 'com.swing.tiktoknocreatbutton', 'com.local.kbdefault',
    'com.wacljcr.suanji', 'com.crctdd.mobileslideshowhook', 'com.custom.mobilebusiness.donk',
    'com.doimty.insulation', 'com.calclog.preview', 'com.facedowntolock',
    'com.valo.reader.tweaks', 'com.82flex.removewidgetbg', 'com.fan.ring',
    'com.sini.vitreuxpopupopaque', 'com.hang.keyboardeffects', 'com.notweakonce',
    'com.icraze.keepmyjb', 'com.wkk.photohide', 'com.squidforce.hidenotificationbadges',
    'com.llld.bfb', 'com.HBWechatHelper.ailun',
}

# 自研二改：本人仓库的包（按标识），或作者/维护者是本人；已安装的优先归自用插件
DEV_IDS = {
    'com.ning.ios27controlcenter', 'com.huayuarc.sneakycam', 'com.fan.ring',
    'com.opa334.choicy', 'org.coolstar.libhooker',
    'org.coolstar.libhooker-configurator', 'com.senrizh.cn',
    'com.sini.menusleepinject', 'com.facedowntolock', 'com.sini.qpbatteryglass',
    'com.tk.fiveglogo', 'com.wkk.photohide', 'com.azzou.rounderls',
    'com.tk.sileodesccn', 'com.dvntm.oledkeyboards', 'com.local.kbdefault',
    'com.notweakonce', 'com.mlgm.pulloverx', 'com.safarix.zh-hans',
    'daniel.batman', 'com.nathan.internalstoragesettings', 'com.ccdatarate',
    'com.wkk.dndmyrecording', 'com.iosdump.zone.longpress',
    'com.sini.vitreuxpopupopaque', 'com.developlab.animationspeed',
    'com.switchdata', 'com.autolockschedule', 'com.fouadraheb.appdata',
}

# 自研二改优先：用户两批截图指定的包，已安装也归自研二改，不进自用插件
DEV_PRIORITY_IDS = {
    # 第一批截图
    'com.notweakonce', 'com.fan.ring', 'com.sini.vitreuxpopupopaque',
    'com.doimty.insulation', 'com.calclog.preview', 'com.facedowntolock',
    'com.valo.reader.tweaks', 'com.local.kbdefault', 'com.kalert.tweak',
    'com.sini.qpbatteryglass', 'com.sini.vitreux', 'com.autolockschedule',
    'com.nathan.internalstoragesettings', 'com.switchdata',
    'com.huayuarc.sneakycam', 'com.spark.snowboard',
    # 第二批截图
    'com.clean.app', 'cn.dao.relaxin.cocoatop', 'com.safarix.zh-hans',
    'com.0xkuj.safarix', 'com.sini.senri', 'com.senrizh.cn',
    'com.dao.settingsrevamp', 'com.shepgoba.settingswidgets',
    'com.fouadraheb.appdata', 'com.p2kdev.applock', 'daniel.batman',
    'com.mlgm.pulloverx', 'com.wkk.hideserialnumber', 'com.dynamicx.tweak',
    'com.sini921.kayokolite', 'com.sini921.lockscreenhelper',
    # 第三批截图
    'com.jaysuen.evocenter', 'com.evgeniy558.controlcenter18',
    'com.ning.ios27controlcenter',
    # 仓库有源码补加
    'com.developlab.animationspeed', 'com.wkk.photohide',
    'org.coolstar.libhooker',
}

# 个别包关键词会误判的，明确指定
OVERRIDES = {
    'cn.zqbb.hello.mnt': '越狱依赖',
    'com.wkk.magicsms': '应用增强',
    'com.wkk.reachplayer': '锁屏桌面',
    'com.xybp888.noapplemobilerepair': '系统增强',
    'com.iosdump.airdrop': '系统增强',
    'com.82flex.unseen': '系统增强',
    'com.yaowell.alarmvibrate': '系统增强',
    'com.wkk.dynamicislandsucai': '美化动画',
    'com.developlab.animationspeed': '系统增强',
    'cn.zqbb.hellospeed': '系统增强',
    'com.fouadraheb.appdata': '工具应用',
    'com.iosdump.appdata': '工具应用',
    'com.mlgm.appdata': '工具应用',
    'com.susudear.appdata': '工具应用',
    'com.wkk.photohide': '相机相册',
    'com.dao.reverie': '汉化翻译',
    'com.wkk.kunicondance': '美化动画',
    'com.lclrc.recordanywhere': '系统增强',
    'com.sharehotspotvpn.tweak': '系统增强',
    'com.xybp888.callassist16.dopamine.roothide': '应用增强',
    'zp.stopshortcutsautomationnotif': '应用增强',
    'cn.llld.ql': '工具应用',
    'com.shepgoba.settingswidgets': '工具应用',
}

def has(text, *words):
    return any(w in text for w in words)

def classify(pkg, name, desc, section, author='', maintainer=''):
    t = (name + ' ' + pkg + ' ' + desc).lower()
    n = name.lower()
    if pkg in DEV_PRIORITY_IDS:
        return '★自研二改'
    if pkg in SELF_IDS:
        return '★自用插件'
    if pkg in DEV_IDS or '一个人的冬季' in author or '一个人的冬季' in maintainer \
            or 'qq570749533' in author or 'qq570749533' in maintainer:
        return '★自研二改'

    if pkg in OVERRIDES:
        return OVERRIDES[pkg]
    if pkg in DEPENDENCY_IDS:
        return '越狱依赖'
    # 键盘先于微信：微信输入法皮肤归键盘
    if has(n, '键盘', '输入法', 'keyboard', 'keybar', 'kbapp') or pkg in ('com.local.kbdefault', 'com.stobhk.keyboardprewarm', 'com.sini.swipeselection', 'cn.octoforce.squidextender', 'com.boardswipe'):
        return '键盘输入'
    if has(t, '微信', 'wechat', 'wcpulse', 'wxnointerrupt', 'miyou', 'pkc', '主题盒子'):
        return '微信插件'
    if has(t, '抖音', 'aweme', 'tiktok', 'awej', '抖⁺'):
        return '抖音插件'
    if has(n, '汉化', '简体中文', '中文包', '中文版') and not has(n, 'cocoatop', 'rootHidepatcher'.lower()):
        return '汉化翻译'
    if has(t, 'telegram', 'swiftgram', 'turrit', 'tg助手', 'tgm', 'tgglass', 'instagram', 'ryukgram', '推特', 'neofreebird', 'qq彩虹', 'qqencryption', 'qq 增强'):
        return '社交应用'
    if has(n, '去广告', 'noads', 'no ads') or has(desc, '去广告', '去除广告', '去启动广告'):
        return '去广告'
    # 控制中心：名称/标识带 CC 或描述明确是控制中心模块
    if has(n, '控制中心', 'controlcenter', 'control center', 'evo center') or \
       re.search(r'(^|\.)cc[a-z]', pkg) or pkg in (
        'com.switchdata', 'com.fan.ring', 'com.minis.cclighttime',
        'com.doimty.nrmanager', 'com.huayuarc.vpncc', 'com.brkr1.tweaks.betterccvpn',
        'center.ccvpn', 'com.ccdnd', 'com.ccrespring', 'com.sini.ccrespring',
        'netskao.quantumultxlauncher', 'com.wkk.cctunneltap',
        'com.netskao.ccquantumultxswitch', 'com.ttt.cccurrentmodule',
        'com.love.betterccbrightness', 'com.lenglengyu.passbyccs',
        'com.kingpuffdaddi.control-center.ccvpn.surge', 'com.nan.enableccmutemodule',
        'com.yaowell.batterymirrorlite', 'com.yaowell.cowbellx',
        'com.yaowell.hideavcontrols', 'com.crctdd.detent',
        'com.llld.bfb', 'com.wkk.dynamicislandsucai'):
        return '控制中心'
    if has(n, '相机', '相册', '照片', 'camera', 'photo', 'sneakycam', 'lenslock'):
        return '相机相册'
    if has(n, '玻璃', 'glass', '主题', 'snowboard', '壁纸', 'zone', 'stella', '动画',
           'animation', '季伯灯', '宠物', '跳舞', '蹦迪', '圣诞', '写轮眼', '头像旋转',
           '液态', 'vitreux', 'liqlite', 'darkicon', 'duoicon', 'ambientbadge', 'lunora',
           'bordermarquee', 'islandpika', 'springdance', 'merrychristmas', 'fizz',
           'physpringboard', 'cursorpro', 'silkcursor', '光标', 'daynightswitch',
           'oled dark', 'popoutbuttons', 'dynamicx', 'dynamicnotland', '熄屏', 'tvlock',
           '皮卡丘', 'pkq', 'xly', '来电流光', 'edgering', 'driftx', '锁屏特效') or \
       has(desc, '液态玻璃', '玻璃效果', '玻璃质感', '注销动画', '关屏动画', '熄屏动画',
           '锁屏动画', '下雪', '跑马灯', '主题引擎', '交互壁纸', '视频壁纸', '图标动画',
           '卸载动画', '桌面动画', '过渡动画', '充电动画', '跳舞动画', '交互动画'):
        return '美化动画'
    if has(n, '锁屏', 'lockscreen', 'rounderls', 'griddy', '随意摆', 'appbadge', '应用胶囊',
           '状态栏', 'statusbar', '灵动岛', '小组件', 'widget', 'folder', '文件夹',
           '底栏倒影', 'dockdaoying', '负一屏', '角标', 'badge', 'fakesignal', '5gᴀ',
           'fiveglogo', 'indicators', 'quickactions', 'quickpowerbutton', 'lockscreenhelper',
           'springboardaction', 'itsevanesco', 'lstimeseconds', '锁屏时间', '时间卡片',
           'weatherclock', 'dateinfo', '时间胶囊', '通知', 'notification', 'axon', 'senri',
           'notifly', 'invisinotif', '透明小组件', 'removewidgetbg', '桌面', '主屏',
           '图标', 'dynamic island', 'perfectdynamiclsland', '灵动通知') or \
       has(desc, '锁屏通知', '锁屏时钟', '锁屏时间', '锁定屏幕', '通知堆栈', '通知中心',
           '通知横幅', '主屏幕上', '桌面图标', '状态栏', '灵动岛', '负一屏', '小部件',
           '文件夹布局', '程序坞', 'dock'):
        return '锁屏桌面'
    if has(t, 'safari', 'app store', 'appstore', 'infuse', 'youtube', 'ytkace', '电信', '联通',
           '彩云天气', '番茄', '转转', '闪连', '计算器', 'calculator', 'suanji', '算迹',
           '闹钟', 'alarm', 'sleeperx', '备忘录', '指南针', 'compass', '电话助手', 'callassist',
           '读不舍手', '爱下电子书', 'chatgpt', '快捷指令', 'shortcuts', 'powercuts',
           '文件 app', 'filesbrowsingonly', 'fileenhan', '时钟', 'gradient sound'.replace(' ',''),
           'gradientsound', '爱思助手', '宝藏助手', 'storeswitcher', '账号切换',
           'encore', 'stayput', 'storeid', 'appstoretroller', 'disupdateapp',
           'akduafix', '应用商店登录'):
        return '应用增强'
    if has(t, 'filza', 'appdata', 'choicy', 'crane', '清理', 'clean', 'icleaner', 'voidy',
           '剪贴板', 'kayoko', '截图', 'scrollshot', 'shellx', 'cocoatop', '进程查看',
           'flex', 'edit prefs', 'editprefs', '使用统计', 'appusagestats', 'pullover',
           '悬浮多任务', 'locktouchx', '生物识别锁', 'applock', '应用锁', ' kayoko',
           'hello ips', '分析数据', 'hello app', 'editprefs', 'prefnest', 'settingsrevamp',
           'settingswidgets', 'stheno', '设置自定义', '整理设置', '归类插件',
           'hammmer', 'hammer it', '文字或翻译', 'autoscroll', '自动滚动',
           'jumpselect', '应用跳转', 'urlschemeguard', '拦截跳转', 'afaker', '伪装电量',
           'hideserialnumber', '序列号', 'zaire', '存储页面'):
        return '工具应用'
    if has(t, '电池', 'battery', '温控', 'cpu', '120hz', 'promotion', '内存', 'memory',
           'memtrim', '后台', '保活', 'stayalive', '温控', 'insulation', '解除温控',
           '充电', 'charging', 'chargelimiter', '低电量', 'lowpower', '电源', 'power',
           '注销', 'respring', '重启', '手势', 'gesture', '左滑返回', 'leftpan',
           '音量', 'volume', '亮度', 'brightness', '音质', 'audioboost', '音频', 'audio',
           '录屏', 'record', '截图检测', 'unseen', '勿扰', 'dnd', '专注模式',
           'wifi', 'wi-fi', 'vpn', '网络', 'network', '热点', 'hotspot', '5g', '频段',
           '飞行模式', 'airplane', 'airdrop', '隔空投送', '自动锁定', 'autolock',
           'face', '面容', '密码', 'passcode', 'nopass', '锁屏后保持', 'fiona',
           'siri', '验证码', 'verify', '短信', '通话', 'call', 'carrier', '运营商',
           '弹窗', 'pop', '系统更新', 'keepmyjb', '动画速度', 'animationspeed', '加速',
           'speed', '性能', 'performance', 'swapmem', '交换', 'reverie', '休眠',
           '位置', 'location', 'allowlocation', '后台读取相册', 'nobgalbum',
           'drag', '拖拽', 'apthook', '后台预热', 'dasx', 'stopautolaunch', '热加载',
           '后台守护', 'zombie', 'memorystatus', '3q', 'squidgesture', '手势增强',
           '画中画', 'pip', 'freePIP'.lower(), '窗口', 'detent', '震动', 'vibrate',
           '闹钟仍', 'alarmvibrate', 'flashlight', '手电筒', '系统', 'system',
           'springboard', '注销后', 'crash', '崩溃', '安全', 'lockdown', '防护',
           'complicationsfix', 'darkpods', 'airpods', 'internalstorage', '内部存储',
           '存储设置', '设置', 'settings', 'sileo', '插件', 'tweak'):
        return '系统增强'
    return '其他插件'

def main():
    txt = open('Packages', encoding='utf-8').read()
    out, counts = [], collections.Counter()
    for block in txt.split('\n\n'):
        if not block.strip():
            out.append(block); continue
        lines = block.split('\n')
        fields = {}
        for line in lines:
            if ': ' in line and not line.startswith(' '):
                k, v = line.split(': ', 1); fields.setdefault(k, v.strip())
        section = classify(fields.get('Package',''), fields.get('Name',''),
                           fields.get('Description',''), fields.get('Section',''),
                           fields.get('Author',''), fields.get('Maintainer',''))
        counts[section] += 1
        new_lines, done = [], False
        for line in lines:
            if line.startswith('Section:'):
                new_lines.append('Section: ' + section); done = True
            else:
                new_lines.append(line)
        if not done:
            # 无 Section 的包插到 Version 后面
            idx = next((i for i,l in enumerate(new_lines) if l.startswith('Version:')), 0)
            new_lines.insert(idx + 1, 'Section: ' + section)
        out.append('\n'.join(new_lines))
    open('Packages', 'w', encoding='utf-8').write('\n\n'.join(out))
    print('sections:', dict(counts.most_common()))

if __name__ == '__main__':
    main()
