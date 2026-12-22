# PC 微信 / 微信开发者工具：键盘与鼠标瞄准实战笔记

> 适用：Cocos Creator 3.8.6 微信小游戏，目标包含 Windows/macOS 微信 PC 客户端与微信开发者工具。其它引擎/版本请先自行验证同类 gating，不要盲抄。
> 来源：一个 Cocos Creator 3.8.6 微信小游戏项目的 PC 端修复复盘（已去品牌化）。
> 说明：下文以一款横屏钩索对战小游戏为案例（主操作叫“出钩”，另有 Q/E/F 技能）；其它玩法把“出钩键/技能”映射成你的主操作/按钮即可。键盘源 gating、独立输入源、双来源去重、失焦释放、鼠标拖按引导的思路可复用。

## 1. 现象与根因：提示有了，但 WASD 完全没反应

**现象**：`Platform.isPC` 在微信开发者工具里为 true，界面正确显示 PC 键位提示；但按 WASD/空格/Q/E/F 完全没反应。

**根因不在业务按键处理，而在引擎键盘输入源未注册**：

- `pal/system-info/minigame/system-info.js`（Cocos 3.8.6）：
  ```js
  const isPCWechat = WECHAT && this.os === OS.WINDOWS && !minigame.isDevTool;
  // 特征表
  [Feature.EVENT_KEYBOARD]: isPCWechat,
  [Feature.EVENT_MOUSE]: isPCWechat,
  ```
- `pal/input/minigame/keyboard-input.js` 只在 `systemInfo.hasFeature(Feature.EVENT_KEYBOARD)` 为真时才调用 `wx.onKeyDown/onKeyUp`。
- 结果：**微信开发者工具（isDevTool=true）** 和 **macOS 微信（os=OSX，不是 WINDOWS）** 下引擎根本不订阅键盘事件 → `input.on(Input.EventType.KEY_DOWN)` 永不触发。原先只有 Windows 微信 PC 真机（非 devtools）能走通。
- 微信开发者工具基础库本身提供 `wx.onKeyDown/offKeyDown/onKeyUp/offKeyUp`（开发者工具还有全局 keydown/keyup 转发链路）；问题只是 Cocos 引擎没订阅。
- 旧测试只直接调用 `app.onKeyDown({ keyCode })`，绕过了真实事件来源，因此漏测。

## 2. 修复方案：独立键盘输入源

新增 `input/PcKeyboardInput.ts`，**不要只接引擎 `input.on(KEY_DOWN/UP)`**：

```ts
// 关键点：
// 1) 直接监听微信 PC 键盘 API（开发者工具与 Windows/macOS PC 微信通用）
wx.onKeyDown(this.handleWxDown);
wx.onKeyUp(this.handleWxUp);
// 2) 同时用 window keydown/keyup 兜底（桌面浏览器 / 开发者工具 WebView）
window.addEventListener('keydown', this.handleWinDown);
window.addEventListener('keyup', this.handleWinUp);
window.addEventListener('blur', this.handleBlur);
```

要点：

- **归一化** `normalizeKeyboardEvent(raw)`：把 wx `{key, code}` / DOM `KeyboardEvent` `{code,key,keyCode,which}` 转成与引擎 `KeyCode` 一致的数字：
  - `KeyA–KeyZ` → 65–90；`Digit0–9` → 48–57；方向键 → 37–40；`Space`→32；`Escape`→27；`Enter`→13 等。
  - 支持只有 `key` 没有 `code` 的回退（`'w'`/`'W'`、`' '`/`'Spacebar'`、`'ArrowUp'`/`'Up'`、`'Escape'`/`'Esc'`）。
- **双来源去重**：按物理 keyCode 维护 `pressed: Set<number>`；首次按下才触发一次；已按住时来自另一来源的重复 keydown 忽略（但 window 的 `preventDefault` 仍可执行）；任一来源的 keyup 只释放一次，避免 wx 与 window 同时到达时 Q 反复开关、Space 重复出钩。
- **忽略自动重复与输入框**：`event.repeat` 或已按住直接忽略；目标为 `INPUT/TEXTAREA/SELECT/contentEditable` 时不驱动游戏。
- **防粘键**：window 上可识别按键 `preventDefault`；`blur` → `releaseAll()`；游戏 `onGameHide` 时先释放所有键并清空 `keys` 再暂停/切后台；`detach()` 调 `wx.offKeyDown/offKeyUp`（存在时）+ 移除 window 监听并释放。
- **`GameBootstrap`**：去掉 `input.on(KEY_DOWN/UP)` 与 `EventKeyboard/input/Input` 导入；`startAfterPrivacy` 创建 `PcKeyboardInput`，`onDown/onUp` 转 `this.onKeyDown({keyCode})/onKeyUp({keyCode})`；`onDestroy` detach。键位映射与行为不变（WASD/方向键、Space、Q/E/F、P/Esc、R 等）。
- **启动日志**：`console.info('[pc-keyboard] attached', { wxKeyDown, windowKeys })`，真机/开发者工具控制台可核对 `wxKeyDown: true`。
- 开发者工具改完要重新点「编译」加载新构建。

### 平台判定 `Platform.isPC`

- 微信 PC 客户端：优先 `wx.getDeviceInfo()` / `wx.getSystemInfoSync()`；`platform` 为 `windows/mac/macos/darwin/pc/desktop`，或 `deviceType` 为 `pc/desktop`，或 `system` 含 Windows/macOS（且非 iPhone/iPad/Android）→ true；`ios/android` → false；旧基础库缺 `getDeviceInfo` 回退 `getSystemInfoSync`；开发者工具 `devtools` + Windows/macOS → true。
- 缺字段/未知时再按 `navigator.userAgent` 桌面兜底；Node/手机/无法确认环境默认 false（避免误显示键鼠提示）。
- 只用于“显示哪套提示”；键盘输入源建议始终可直接监听，避免平台误判导致彻底没键盘。

## 3. 鼠标瞄准引导（比键盘空格更重要）

**教训**：修好键盘后，如果提示把「空格出钩」放第一，玩家会一直按空格——空格只朝当前面向（最后移动方向）出钩，远程极难命中，玩家反馈“太难勾中了”。PC 端必须把**鼠标按住出钩键拖动瞄准，对准后松手发射**作为主引导。

### 交互事实

- 鼠标按住右下角「出钩」键：`SkillButtons` 把按下点 → 当前鼠标位置的拖动方向写入 `TouchControls.aimDir`，瞄准线随拖动实时转动；松手按该方向 `requestHook(controls.aimDir)` 出钩；拖动距离 ≤18px 不更新瞄准（只点一下=朝当前面向出钩）。
- 鼠标拖左半屏移动：`TouchControls` 的 `onMouseDown/Move/Up` 已有；Cocos 会把鼠标节点事件模拟成触控，所以鼠标可点击/拖动 UI 节点。
- 空格/键盘：WASD/方向键移动（移动方向即朝向）、空格出钩、Q/E/F 技能（朝当前面向）、P/Esc 暂停。

### 引导落点（五处 + 动态反馈）

1. **新手教学**：PC 专用 3 页；第 2 步标题直接叫「鼠标瞄准出钩」，正文先教按住出钩键拖动瞄准线、对准后松手；说明点一下不拖动只朝面向；空格只是近身快出钩、远程用鼠标。教学按钮保留鼠标可点。
2. **局内底部提示**：PC 文案以鼠标为主，例如 `鼠标按住右下角「出钩」键拖动瞄准，对准后松手发射 · WASD / 方向键移动`；不要把空格放第一。
3. **技能钮标签**：PC 出钩键标 `出钩 [鼠标拖瞄]`；其余 `腐烂 [Q]`、`挥击 [E]`、`闪现 [F]`。移动端保持原名称。
4. **大厅玩法说明**：PC 版条目先讲鼠标拖出钩键瞄准/松手发射，再讲空格仅近身快出钩；移动端原文逐字不变。
5. **暂停面板**：PC 底部一行键位/鼠标提示；移动端不创建该节点。
6. **出钩键脉动引导环**：在出钩按钮节点下加独立 Graphics 子节点（不挡点击/布局），PC 每局开场提示可见时画金色/奶油双环并约 11Hz 脉动（半径约 64–69px），首次鼠标拖动瞄准出钩后或回大厅关闭；移动端不显示。
7. **收起条件**：PC 端只有**本次成功出钩来自鼠标按住出钩键拖动瞄准**（`hookDragged`，或 release 坐标超过 18px 阈值）才收起提示+引导环；空格快出钩、未拖动点击不收起。移动端仍任意成功出钩即收起一次性提示；PC 每局开场重新提示/开环。
   - 实现：`SkillButtons` 按下重置 `hookDragged=false`，移动超阈值置 true；`SkillCallbacks.onHook(aimed)`；`GameBootstrap.requestHook(dir, aimed=false)` 记 `pendingFireAimed`；`step` 成功出钩时 `if(!hintDismissed && (!isPC || pendingFireAimed))` 隐藏提示+关环；`pendingFireAimed` 在成功/过期/暂停/被拖拽/结束/开局清零。

### 测试方法（避免只测回调）

- 归一化：wx `{key,code}`、DOM `{code/key/keyCode/which}`、空格/方向键/Esc、未知键。
- 双来源：fake wx + fake window 同时触发，按下/松开只各一次；repeat/INPUT 忽略；blur 释放；detach 解绑。
- 真实 `GameBootstrap`（强制 PC）：用原始 `{key:'w', code:'KeyW'}` 经 `pcKeyboard.handleDown/Up` 驱动，断言玩家实际位移；原始 `Space` 出钩后提示/引导环仍在；等冷却后用出钩按钮真实 UI 坐标调 `onHookTouchStart/Move/End`（拖到左上 dx=-110,dy=+70），断言 `hookDragged/controls.aiming/aimDir`、松手后 `player.hook.dir` 指向左上、提示隐藏+`hookAimGuide=false`；下一局提示/环重现、W 仍移动；布局审计 0。
- 移动端文案、玩法说明、技能名逐字断言不变；移动端触控回归（`testAppFlow` 等）必须同过。

## 4. 检查清单（PC 支持）

- [ ] Windows 微信 PC 真机：WASD/方向键、空格、Q/E/F、P/Esc 正常；鼠标拖出钩键瞄准/松手发射方向正确
- [ ] macOS 微信（如支持）：同样测试；不能因引擎 os 判断仅 Windows 而漏掉
- [ ] 微信开发者工具：重新编译后控制台 `[pc-keyboard] attached {wxKeyDown:true,...}`；点击模拟器画面获得焦点后按键有效
- [ ] 鼠标拖出钩键：拖动时瞄准线转动；松手方向=拖动方向；点一下/空格不会收起鼠标引导
- [ ] 首次拖动瞄准出钩后提示/引导环收起；下一局重新出现；回大厅不残留
- [ ] 窗口失焦、切后台、暂停恢复后无卡键/连续出钩
- [ ] 移动端提示/布局/触控完全不变
- [ ] 键盘/鼠标/触控逻辑与伤害、钩子、地形、关卡数值解耦；未改变平衡
