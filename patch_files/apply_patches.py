#!/usr/bin/env python3
"""Applies the Xtel changes to a checkout of DrKLO/Telegram. Every edit must match exactly the expected
number of places, otherwise the script stops with an error (so a changed upstream never builds silently wrong).
usage: apply_patches.py <telegram-checkout> <files-dir>"""
import glob, os, re, shutil, sys

ROOT = sys.argv[1]
FILES = sys.argv[2]
PACKAGE = "com.xtel.app"
DISTRIBUTOR = "Sadra-ssj"
PINK = "0xffe91e78"
PINK_DARK = "0xffd1146a"

def path(*p):
    return os.path.join(ROOT, *p)

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def write(p, s):
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)

def replace_exact(rel, old, new, count=1):
    p = path(rel)
    s = read(p)
    n = s.count(old)
    if n != count:
        sys.exit(f"PATCH FAILED: {rel}: expected {count} match(es) for {old!r}, found {n}")
    write(p, s.replace(old, new))
    print(f"ok  {rel}: {count} edit(s)")

# 1. package id
replace_exact("gradle.properties", "APP_PACKAGE=org.telegram.messenger", f"APP_PACKAGE={PACKAGE}")

# 2. google-services.json must know the new package (the plugin refuses to build otherwise)
gs = [p for p in glob.glob(path("**", "google-services.json"), recursive=True) if "/build/" not in p]
if not gs:
    sys.exit("PATCH FAILED: no google-services.json found")
for p in gs:
    s = read(p)
    if '"package_name": "org.telegram.messenger' not in s:
        sys.exit(f"PATCH FAILED: unexpected google-services.json: {p}")
    write(p, s.replace('"package_name": "org.telegram.messenger', f'"package_name": "{PACKAGE}'))
    print("ok ", os.path.relpath(p, ROOT))
app_gs = read(path("TMessagesProj_App", "google-services.json"))
for needed in (f'"package_name": "{PACKAGE}"', f'"package_name": "{PACKAGE}.beta"'):
    if needed not in app_gs:
        sys.exit(f"PATCH FAILED: google-services.json lacks {needed}")

# 3. app name
names = 0
for p in glob.glob(path("TMessagesProj", "src", "main", "res", "values*", "strings.xml")):
    s = read(p)
    new, n = re.subn(r'(<string name="AppName">)[^<]*(</string>)', r"\1Xtel\2", s)
    if n:
        write(p, new)
        names += n
if names < 5:
    sys.exit(f"PATCH FAILED: AppName replaced only {names} times")
print(f"ok  AppName replaced in {names} language files")
replace_exact("TMessagesProj/src/main/res/values/strings.xml",
              '<string name="TelegramVersion">Telegram for Android %1$s</string>',
              '<string name="TelegramVersion">Xtel for Android %1$s</string>')

# 4. wordmark: font + drawable class
os.makedirs(path("TMessagesProj", "src", "main", "assets", "fonts"), exist_ok=True)
shutil.copy(os.path.join(FILES, "special_elite.ttf"), path("TMessagesProj", "src", "main", "assets", "fonts", "special_elite.ttf"))
shutil.copy(os.path.join(FILES, "XtelLogoDrawable.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelLogoDrawable.java"))
print("ok  font + XtelLogoDrawable.java added")

# 5. use the wordmark wherever the app shows its own name as a logo (login intro, chat list title, stories header)
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
              "logoDrawable = context.getResources().getDrawable(R.drawable.telegram_logo_2).mutate();",
              "logoDrawable = new org.telegram.ui.Components.XtelLogoDrawable();")
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/IntroActivity.java",
              "logoDrawable = context.getResources().getDrawable(R.drawable.telegram_logo).mutate();",
              "logoDrawable = new org.telegram.ui.Components.XtelLogoDrawable();")
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/Stories/DialogStoriesCell.java",
              "telegramLogoView.setImageResource(R.drawable.telegram_logo_2);",
              "telegramLogoView.setImageDrawable(new org.telegram.ui.Components.XtelLogoDrawable());")

# 6. distributor line in Settings (version footer)
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/SettingsActivity.java",
              'String.format(Locale.US, "v%s (%d)\\n%s", pInfo.versionName, code, abi)',
              f'String.format(Locale.US, "v%s (%d)\\n%s\\nDistributed by {DISTRIBUTOR}", pInfo.versionName, code, abi)')

# 7. fewer CPU architectures = much shorter native build (phones are arm64 / armv7)
replace_exact("TMessagesProj_App/build.gradle",
              'abiFilters "armeabi-v7a", "arm64-v8a", "x86", "x86_64"',
              'abiFilters "armeabi-v7a", "arm64-v8a"', count=2)

# 8. own app icon (pink gradient + Xtel wordmark + rocket badge) - replaces Telegram's plane icon files in place
RES = path("TMessagesProj", "src", "main", "res")
n_icons = 0
for dp, _, fs in os.walk(os.path.join(FILES, "icons")):
    for f in fs:
        src = os.path.join(dp, f)
        dst = os.path.join(RES, os.path.relpath(src, os.path.join(FILES, "icons")))
        if not os.path.isfile(dst):
            sys.exit(f"PATCH FAILED: icon target does not exist: {dst}")
        shutil.copy(src, dst)
        n_icons += 1
if n_icons != 25:
    sys.exit(f"PATCH FAILED: expected 25 icon files, copied {n_icons}")
GRADIENT = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <gradient
        android:type="linear"
        android:angle="270"
        android:startColor="#FF78AA"
        android:endColor="#E91E78" />
</shape>
"""
for name in ("icon_background.xml", "icon_background_round.xml"):
    p = os.path.join(RES, "drawable", name)
    if "layer-list" not in read(p):
        sys.exit(f"PATCH FAILED: unexpected {name}")
    write(p, GRADIENT)
MONO = """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
  <path
      android:fillColor="#FFFFFF"
      android:pathData="M22.9,1.3 L1.2,11.6 L10.9,13.6 L16,22.7 Z" />
</vector>
"""
p = os.path.join(RES, "drawable", "icon_plane.xml")
if "<vector" not in read(p):
    sys.exit("PATCH FAILED: unexpected icon_plane.xml")
write(p, MONO)
print(f"ok  icon: {n_icons} images, backgrounds, monochrome")

# 9. welcome splash over the intro: wordmark + "Welcome to Xtel", fade/rise in, then reveal the pages
shutil.copy(os.path.join(FILES, "XtelWelcomeView.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelWelcomeView.java"))
shutil.copy(os.path.join(FILES, "XtelProxyQr.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelProxyQr.java"))
print("ok  XtelProxyQr.java added")
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/IntroActivity.java",
              "        fragmentView = scrollView;",
              "        android.widget.FrameLayout xwelRoot = new android.widget.FrameLayout(context);\n"
              "        xwelRoot.addView(scrollView, org.telegram.ui.Components.LayoutHelper.createFrame(org.telegram.ui.Components.LayoutHelper.MATCH_PARENT, org.telegram.ui.Components.LayoutHelper.MATCH_PARENT));\n"
              "        xwelRoot.addView(new org.telegram.ui.Components.XtelWelcomeView(context), org.telegram.ui.Components.LayoutHelper.createFrame(org.telegram.ui.Components.LayoutHelper.MATCH_PARENT, org.telegram.ui.Components.LayoutHelper.MATCH_PARENT));\n"
              "        fragmentView = xwelRoot;")

# 10. the blue accent of the login steps becomes the Xtel pink
THEME_COLORS = "TMessagesProj/src/main/java/org/telegram/ui/ActionBar/ThemeColors.java"
for old, new in (
    ("defaultColors[key_chats_actionBackground] = 0xff65a9e0;", f"defaultColors[key_chats_actionBackground] = {PINK};"),
    ("defaultColors[key_chats_actionPressedBackground] = 0xff569dd6;", f"defaultColors[key_chats_actionPressedBackground] = {PINK_DARK};"),
    ("defaultColors[key_login_progressInner] = 0xffe1eaf2;", "defaultColors[key_login_progressInner] = 0xfff7d3e4;"),
    ("defaultColors[key_login_progressOuter] = 0xff62a0d0;", f"defaultColors[key_login_progressOuter] = {PINK};"),
    ("defaultColors[key_windowBackgroundWhiteLinkText] = TELEGRAM_COLOR_TEXT;", f"defaultColors[key_windowBackgroundWhiteLinkText] = {PINK};"),
    ("defaultColors[key_changephoneinfo_image2] = TELEGRAM_COLOR;", f"defaultColors[key_changephoneinfo_image2] = {PINK};"),
):
    replace_exact(THEME_COLORS, old, new)

# 11. the intro/login steps are painted with the brand blue constants - make them Xtel pink too
for old, new in (
    ("public static final int TELEGRAM_COLOR = 0xFF229AF0;", f"public static final int TELEGRAM_COLOR = 0xffe91e78;"),
    ("defaultColors[key_featuredStickers_addButton] = TELEGRAM_COLOR;", f"defaultColors[key_featuredStickers_addButton] = {PINK};"),
    ("defaultColors[key_featuredStickers_addButton2] = 0xFF56baf0;", "defaultColors[key_featuredStickers_addButton2] = 0xfff4529a;"),
    ("defaultColors[key_featuredStickers_addButtonPressed] = 0xff2288d1;", f"defaultColors[key_featuredStickers_addButtonPressed] = {PINK_DARK};"),
):
    replace_exact(THEME_COLORS, old, new)

# 12. "Scan QR Code" in proxy settings: scans a t.me/proxy or tg://proxy code and offers to add it
PROXY_LIST = "TMessagesProj/src/main/java/org/telegram/ui/ProxyListActivity.java"
replace_exact(PROXY_LIST,
              "    private int proxyAddRow;",
              "    private int proxyAddRow;\n    private int proxyScanRow = -1;")
replace_exact(PROXY_LIST,
              "        proxyAddRow = rowCount++;\n        proxyShadowRow = rowCount++;",
              "        proxyAddRow = rowCount++;\n        proxyScanRow = rowCount++;\n        proxyShadowRow = rowCount++;")
replace_exact(PROXY_LIST,
              "                    if (position == proxyAddRow) {\n"
              "                        textCell.setText(getString(R.string.AddProxy), deleteAllRow != -1);\n"
              "                    } else if (position == deleteAllRow) {",
              "                    if (position == proxyAddRow) {\n"
              "                        textCell.setText(getString(R.string.AddProxy), deleteAllRow != -1);\n"
              "                    } else if (position == proxyScanRow) {\n"
              "                        textCell.setText(getString(R.string.ScanQrCode), false);\n"
              "                    } else if (position == deleteAllRow) {")
replace_exact(PROXY_LIST,
              "            } else if (position == proxyAddRow) {\n"
              "                presentFragment(new ProxySettingsActivity());\n"
              "            } else if (position == deleteAllRow) {",
              "            } else if (position == proxyAddRow) {\n"
              "                presentFragment(new ProxySettingsActivity());\n"
              "            } else if (position == proxyScanRow) {\n"
              "                scanProxyQr();\n"
              "            } else if (position == deleteAllRow) {")
replace_exact(PROXY_LIST,
              "            } else if (position == proxyAddRow || position == deleteAllRow) {",
              "            } else if (position == proxyAddRow || position == proxyScanRow || position == deleteAllRow) {")
replace_exact(PROXY_LIST,
              "position == proxyAddRow || position == deleteAllRow || position >= proxyStartRow",
              "position == proxyAddRow || position == proxyScanRow || position == deleteAllRow || position >= proxyStartRow")
replace_exact(PROXY_LIST,
              "    @Override\n    public boolean isSupportEdgeToEdge() {",
              "    private void scanProxyQr() {\n"
              "        CameraScanActivity.showAsSheet(this, false, CameraScanActivity.TYPE_QR, new CameraScanActivity.CameraScanActivityDelegate() {\n"
              "            @Override\n"
              "            public void didFindQr(String text) {\n"
              "                org.telegram.ui.Components.XtelProxyQr.handle(getParentActivity(), text);\n"
              "            }\n"
              "        });\n"
              "    }\n\n"
              "    @Override\n    public boolean isSupportEdgeToEdge() {")

# 13. Chat Settings rows: rich gold, bronze and purple icons instead of the stock blue
THEME_ACTIVITY = "TMessagesProj/src/main/java/org/telegram/ui/ThemeActivity.java"
for row, drawable, flag, color in (
    ("ChangeChatBackground", "R.drawable.msg_background", "changeUserColor >= 0", "0xffd4a017"),
    ("EditCurrentTheme", "R.drawable.msg_theme", "true", "0xffb87333"),
    ("CreateNewTheme", "R.drawable.msg_colors", "false", "0xff8e44ad"),
):
    replace_exact(THEME_ACTIVITY,
                  "                        cell.setColors(Theme.key_windowBackgroundWhiteBlueText4, Theme.key_windowBackgroundWhiteBlueText4);\n"
                  f"                        cell.setTextAndIcon(getString(R.string.{row}), {drawable}, {flag});",
                  "                        cell.setColors(-1, Theme.key_windowBackgroundWhiteBlueText4);\n"
                  f"                        cell.setTextAndIcon(getString(R.string.{row}), {drawable}, {flag});\n"
                  f"                        cell.getImageView().setColorFilter(new android.graphics.PorterDuffColorFilter({color}, android.graphics.PorterDuff.Mode.SRC_IN));")

# 14. chat list: no permanent search box - a magnifier in the top bar opens it on tap
DIALOGS = "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java"
replace_exact(DIALOGS,
              "        if (initialDialogsType == DIALOGS_TYPE_ADD_USERS_TO || isArchive() && getDialogsArray(currentAccount, initialDialogsType, folderId, false).isEmpty()) {\n"
              "            searchItem.setVisibility(View.GONE);\n"
              "        }\n"
              "        searchItem.setVisibility(View.GONE);",
              "        if (initialDialogsType == DIALOGS_TYPE_ADD_USERS_TO || isArchive() && getDialogsArray(currentAccount, initialDialogsType, folderId, false).isEmpty()) {\n"
              "            searchItem.setVisibility(View.GONE);\n"
              "        }")
replace_exact(DIALOGS,
              "            if (!actionModeFullyShowed) {\n                t += dp(SEARCH_FIELD_HEIGHT);\n            }",
              "            if (!actionModeFullyShowed) {\n                t += (int) (dp(SEARCH_FIELD_HEIGHT) * animatorSearchVisible.getFloatValue());\n            }")
replace_exact(DIALOGS,
              "        final float factor2 = Math.max(searchFieldVisible, alphaByScrollOffset * (1f - getRightSlidingProgress()));\n"
              "\n"
              "        final float alpha = factor0 * factor1 * factor2;\n"
              "\n"
              "        fragmentSearchField.setAlpha(alpha);\n"
              "        fragmentSearchField.setVisibility(alpha > 0 ? View.VISIBLE : View.GONE);",
              "        final float factor2 = searchFieldVisible;\n"
              "\n"
              "        final float alpha = factor0 * factor1 * factor2;\n"
              "\n"
              "        fragmentSearchField.setAlpha(alpha);\n"
              "        final int searchFieldVisibility = alpha > 0 ? View.VISIBLE : View.GONE;\n"
              "        if (fragmentSearchField.getVisibility() != searchFieldVisibility) {\n"
              "            fragmentSearchField.setVisibility(searchFieldVisibility);\n"
              "            if (viewPages != null) {\n"
              "                for (int a = 0; a < viewPages.length; a++) {\n"
              "                    if (viewPages[a] != null && viewPages[a].listView != null) {\n"
              "                        viewPages[a].listView.requestLayout();\n"
              "                    }\n"
              "                }\n"
              "            }\n"
              "        }")
replace_exact(DIALOGS,
              "    private int getMaxScrollYOffset() {\n"
              "        if (hasStories) {\n"
              "            return dp(DialogStoriesCell.HEIGHT_IN_DP) + dp(SEARCH_FIELD_HEIGHT);\n"
              "        } else {\n"
              "            return dp(SEARCH_FIELD_HEIGHT);\n"
              "        }\n"
              "    }",
              "    private int getMaxScrollYOffset() {\n"
              "        final int searchPart = fragmentSearchField != null && fragmentSearchField.getVisibility() == View.VISIBLE ? dp(SEARCH_FIELD_HEIGHT) : 0;\n"
              "        if (hasStories) {\n"
              "            return dp(DialogStoriesCell.HEIGHT_IN_DP) + searchPart;\n"
              "        } else {\n"
              "            return searchPart;\n"
              "        }\n"
              "    }")

# 15. forwarding starts with a folder sheet, so the destination chat is a couple of taps away
shutil.copy(os.path.join(FILES, "XtelForwardSheet.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelForwardSheet.java"))
print("ok  XtelForwardSheet.java added")
CHAT = "TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java"
replace_exact(CHAT,
              "        super.onTransitionAnimationEnd(isOpen, backward);\n",
              "        super.onTransitionAnimationEnd(isOpen, backward);\n"
              "        // Count a real chat-open transition, not every Android activity resume.\n"
              "        if (isOpen && chatMode == MODE_DEFAULT && dialog_id != 0 && !isInPreviewMode() && quickReplyShortcut == null) {\n"
              "            org.telegram.messenger.XtelChatFolders.recordVisit(currentAccount, dialog_id);\n"
              "            getMessagesController().sortDialogs(null);\n"
              "            getNotificationCenter().postNotificationName(NotificationCenter.dialogsNeedReload, true);\n"
              "        }\n")
replace_exact(CHAT,
              "        args.putBoolean(\"canSelectTopics\", true);\n"
              "        DialogsActivity fragment = new DialogsActivity(args);\n"
              "        fragment.setDelegate(ChatActivity.this);\n"
              "        presentFragment(fragment);",
              "        args.putBoolean(\"canSelectTopics\", true);\n"
              "        new org.telegram.ui.Components.XtelForwardSheet(getParentActivity(), currentAccount, getResourceProvider(), folderId -> {\n"
              "            args.putInt(\"folderId\", folderId);\n"
              "            DialogsActivity forwardFragment = new DialogsActivity(args);\n"
              "            forwardFragment.setDelegate(ChatActivity.this);\n"
              "            presentFragment(forwardFragment);\n"
              "        }).show();")
replace_exact(CHAT,
              "                args.putBoolean(\"hasInvoice\", forwardingMessage.isInvoice());\n"
              "                args.putBoolean(\"canSelectTopics\", true);\n"
              "                DialogsActivity fragment = new DialogsActivity(args);\n"
              "                fragment.setDelegate(this);\n"
              "                presentFragment(fragment);\n"
              "                break;",
              "                args.putBoolean(\"hasInvoice\", forwardingMessage.isInvoice());\n"
              "                args.putBoolean(\"canSelectTopics\", true);\n"
              "                new org.telegram.ui.Components.XtelForwardSheet(getParentActivity(), currentAccount, getResourceProvider(), folderId -> {\n"
              "                    args.putInt(\"folderId\", folderId);\n"
              "                    DialogsActivity forwardFragment = new DialogsActivity(args);\n"
              "                    forwardFragment.setDelegate(ChatActivity.this);\n"
              "                    presentFragment(forwardFragment);\n"
              "                }).show();\n"
              "                break;")


# 16. chat folder tabs get their own Xtel glyphs (groups / channels / supergroups / users / owner / favourites / bots)
shutil.copy(os.path.join(FILES, "XtelFolderIcons.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelFolderIcons.java"))
n_folder_icons = 0
for f in sorted(os.listdir(os.path.join(FILES, "folder_icons"))):
    if f.endswith(".xml"):
        shutil.copy(os.path.join(FILES, "folder_icons", f), os.path.join(RES, "drawable", f))
        n_folder_icons += 1
if n_folder_icons != 13:
    sys.exit(f"PATCH FAILED: expected 13 folder icons, copied {n_folder_icons}")
print("ok  XtelFolderIcons.java + 13 folder/menu icons added")

FILTER_TABS = "TMessagesProj/src/main/java/org/telegram/ui/Components/FilterTabsView.java"
replace_exact(FILTER_TABS,
              "        public boolean isDefault;\n"
              "        public boolean isLocked;\n"
              "        public boolean noanimate;",
              "        public boolean isDefault;\n"
              "        public boolean isLocked;\n"
              "        public boolean noanimate;\n"
              "        public int iconRes;\n"
              "        public boolean xtelIconOnly;")

replace_exact(FILTER_TABS,
              "        public int getWidth(boolean store) {",
              "        /** Xtel item 4: the drawn width of the title. An icon-only tab draws no title at all, but its\n"
              "         *  name stays in tab.title, so the screen reader and edit mode still read the folder name. */\n"
              "        public int getXtelTitleWidth() {\n"
              "            return xtelIconOnly ? 0 : titleWidth;\n"
              "        }\n\n"
              "        public int getWidth(boolean store) {")
replace_exact(FILTER_TABS,
              "            int width = titleWidth = (int) Math.ceil(HintView2.measureCorrectly(title, textPaint));",
              "            int width = titleWidth = xtelIconOnly ? 0 : (int) Math.ceil(HintView2.measureCorrectly(title, textPaint));\n"
              "            if (iconRes != 0) {\n"
              "                width += dp(19);\n"
              "            }")
replace_exact(FILTER_TABS,
              "        private StaticLayout textLayout;\n        private int textOffsetX;",
              "        private StaticLayout textLayout;\n        private int textOffsetX;\n"
              "        private Drawable xtelIconDrawable;\n"
              "        private int xtelIconRes;")
replace_exact(FILTER_TABS,
              "            tabWidth = currentTab.titleWidth + ((countWidth != 0 && !animateCounterRemove) ? countWidth + dp(-2 * (counterText != null ? 1.0f : editingStartAnimationProgress)) : 0);\n"
              "            float textX = (getMeasuredWidth() - tabWidth) / 2f;",
              "            final int xtelIconSpace = currentTab.iconRes != 0 ? dp(16) : 0;\n"
              "            tabWidth = currentTab.getXtelTitleWidth() + xtelIconSpace + ((countWidth != 0 && !animateCounterRemove) ? countWidth + dp(-2 * (counterText != null ? 1.0f : editingStartAnimationProgress)) : 0);\n"
              "            float textX = (getMeasuredWidth() - tabWidth) / 2f + xtelIconSpace;\n"
              "            if (currentTab.iconRes != 0) {\n"
              "                if (xtelIconDrawable == null || xtelIconRes != currentTab.iconRes) {\n"
              "                    xtelIconDrawable = ContextCompat.getDrawable(getContext(), currentTab.iconRes);\n"
              "                    if (xtelIconDrawable != null) {\n"
              "                        xtelIconDrawable = xtelIconDrawable.mutate();\n"
              "                    }\n"
              "                    xtelIconRes = currentTab.iconRes;\n"
              "                }\n"
              "                if (xtelIconDrawable != null) {\n"
              "                    xtelIconDrawable.setColorFilter(new PorterDuffColorFilter(textPaint.getColor(), PorterDuff.Mode.SRC_IN));\n"
              "                    final int xtelIconSize = dp(12);\n"
              "                    final int xtelIconX = (int) (textX - xtelIconSpace + dp(2));\n"
              "                    final int xtelIconY = (getMeasuredHeight() - xtelIconSize) / 2;\n"
              "                    xtelIconDrawable.setBounds(xtelIconX, xtelIconY, xtelIconX + xtelIconSize, xtelIconY + xtelIconSize);\n"
              "                    xtelIconDrawable.draw(canvas);\n"
              "                }\n"
              "            }")
replace_exact(FILTER_TABS,
              "            int tabWidth = currentTab.titleWidth + (countWidth != 0 ? countWidth + dp(6 * (counterText != null ? 1.0f : editingStartAnimationProgress)) : 0);\n"
              "            int textX = (getMeasuredWidth() - tabWidth) / 2;",
              "            final int xtelIconSpace = currentTab.iconRes != 0 ? dp(16) : 0;\n"
              "            int tabWidth = currentTab.getXtelTitleWidth() + xtelIconSpace + (countWidth != 0 ? countWidth + dp(6 * (counterText != null ? 1.0f : editingStartAnimationProgress)) : 0);\n"
              "            int textX = (getMeasuredWidth() - tabWidth) / 2 + xtelIconSpace;")
replace_exact(FILTER_TABS,
              "            if (!TextUtils.equals(currentTab.title, currentText)) {\n"
              "                currentText = currentTab.title;\n"
              "                textLayout = new StaticLayout(currentText, textPaint, dp(400), Layout.Alignment.ALIGN_NORMAL, 1.0f, 0, false);\n"
              "                textLayoutEmojis = AnimatedEmojiSpan.update(currentTab.noanimate ? AnimatedEmojiDrawable.CACHE_TYPE_NOANIMATE_FOLDER : AnimatedEmojiDrawable.CACHE_TYPE_MESSAGES, this, textLayoutEmojis, textLayout);\n"
              "                textHeight = textLayout.getHeight();\n"
              "                textOffsetX = (int) -textLayout.getLineLeft(0);\n"
              "            }",
              "            if (currentTab.xtelIconOnly ? textLayout != null : (textLayout == null || !TextUtils.equals(currentTab.title, currentText))) {\n"
              "                if (currentTab.xtelIconOnly) {\n"
              "                    // Xtel item 4: only the glyph is drawn; the whole folder name stays on the tab for the\n"
              "                    // screen reader, so accessibility and edit mode keep reading it\n"
              "                    textLayout = null;\n"
              "                    currentText = null;\n"
              "                    textHeight = 0;\n"
              "                } else {\n"
              "                    currentText = currentTab.title;\n"
              "                    textLayout = new StaticLayout(currentText, textPaint, dp(400), Layout.Alignment.ALIGN_NORMAL, 1.0f, 0, false);\n"
              "                    textLayoutEmojis = AnimatedEmojiSpan.update(currentTab.noanimate ? AnimatedEmojiDrawable.CACHE_TYPE_NOANIMATE_FOLDER : AnimatedEmojiDrawable.CACHE_TYPE_MESSAGES, this, textLayoutEmojis, textLayout);\n"
              "                    textHeight = textLayout.getHeight();\n"
              "                    textOffsetX = (int) -textLayout.getLineLeft(0);\n"
              "                }\n"
              "            }")
replace_exact(FILTER_TABS,
              "            if (lastTitle != null && !currentTab.title.equals(lastTitle)) {",
              "            if (!currentTab.xtelIconOnly && lastTitle != null && !currentTab.title.equals(lastTitle)) {")
replace_exact(FILTER_TABS,
              "    public int getTabsCount() {",
              "    /**\n"
              "     * Xtel item 4: the glyph of a folder tab. The icon-only flag is set together with the glyph, so the\n"
              "     * width of the strip is corrected once - the tab keeps its whole name for the screen reader and\n"
              "     * edit mode, only the drawing shows the glyph alone.\n"
              "     */\n"
              "    public void setXtelFolderGlyph(int position, int glyphRes, boolean iconOnly) {\n"
              "        if (position < 0 || position >= tabs.size()) {\n"
              "            return;\n"
              "        }\n"
              "        final Tab tab = tabs.get(position);\n"
              "        final int before = tab.getWidth(true);\n"
              "        tab.iconRes = glyphRes;\n"
              "        tab.xtelIconOnly = iconOnly;\n"
              "        allTabsWidth += tab.getWidth(true) - before;\n"
              "    }\n\n"
              "    public int getTabsCount() {")
replace_exact(DIALOGS,
              "                        filterTabsView.addTab(a, filter.localId, filter.name, filter.entities, filter.title_noanimate, false, filters.get(a).locked);\n"
              "                    }\n"
              "                }",
              "                        filterTabsView.addTab(a, filter.localId, filter.name, filter.entities, filter.title_noanimate, false, filters.get(a).locked);\n"
              "                    }\n"
              "                    filterTabsView.setXtelFolderGlyph(filterTabsView.getTabsCount() - 1, org.telegram.ui.Components.XtelFolderIcons.iconFor(currentAccount, filters.get(a)), xtelIconTabs);\n"
              "                }")

# 17. deleting a chat also drops its draft on the server, so an unsent message can never bring the chat back
replace_exact("TMessagesProj/src/main/java/org/telegram/messenger/MessagesController.java",
              "                getMediaDataController().cleanDraft(did, 0, false);\n",
              "                getMediaDataController().cleanDraft(did, 0, false);\n"
              "                getMediaDataController().clearDraftOnServer(did);\n"
              "                XtelChatFolders.removeVisit(currentAccount, did);\n")
replace_exact("TMessagesProj/src/main/java/org/telegram/messenger/MediaDataController.java",
              "    public void beginTransaction() {",
              "    public void clearDraftOnServer(long dialogId) {\n"
              "        if (DialogObject.isEncryptedDialog(dialogId)) {\n"
              "            return;\n"
              "        }\n"
              "        final TLRPC.InputPeer peer = getMessagesController().getInputPeer(dialogId);\n"
              "        if (peer == null) {\n"
              "            return;\n"
              "        }\n"
              "        TLRPC.TL_messages_saveDraft req = new TLRPC.TL_messages_saveDraft();\n"
              "        req.peer = peer;\n"
              "        req.message = \"\";\n"
              "        req.no_webpage = false;\n"
              "        getConnectionsManager().sendRequest(req, (response, error) -> {\n"
              "        });\n"
              "    }\n\n"
              "    public void beginTransaction() {")

# 18. Xtel side menu: a rounded sheet from the left, opened by our own three-bar glyph
shutil.copy(os.path.join(FILES, "XtelSideMenu.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelSideMenu.java"))
print("ok  XtelSideMenu.java added")
replace_exact(DIALOGS,
              "        searchItem = menu.addItem(0, R.drawable.outline_header_search).setIsSearchField(true, false);",
              "        searchItem = menu.addItem(0, R.drawable.outline_header_search).setIsSearchField(true, false);\n"
              "        final android.widget.ImageView xtelMenuItem = new android.widget.ImageView(context);\n"
              "        xtelMenuItem.setImageResource(R.drawable.xtel_menu);\n"
              "        xtelMenuItem.setScaleType(android.widget.ImageView.ScaleType.CENTER);\n"
              "        xtelMenuItem.setColorFilter(Theme.getColor(Theme.key_actionBarDefaultIcon), android.graphics.PorterDuff.Mode.SRC_IN);\n"
              "        xtelMenuItem.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_actionBarDefaultSelector), 2));\n"
              "        actionBar.addView(xtelMenuItem, org.telegram.ui.Components.LayoutHelper.createFrame(48, 48, (android.view.Gravity.LEFT | android.view.Gravity.CENTER_VERTICAL), 2f, 0f, 0f, 0f));\n"
              "        xtelMenuItem.setContentDescription(\"Xtel\");\n"
              "        xtelMenuItem.setOnClickListener(v -> {\n"
              "            if (getParentActivity() == null) {\n"
              "                return;\n"
              "            }\n"
              "            final android.view.View xtelRoot = getParentActivity().findViewById(android.R.id.content);\n"
              "            if (xtelRoot instanceof android.view.ViewGroup) {\n"
              "                org.telegram.ui.Components.XtelSideMenu.show((android.view.ViewGroup) xtelRoot, currentAccount, fragment -> presentFragment(fragment));\n"
              "            }\n"
              "        });\n"
              "        if (onlySelect) {\n"
              "            xtelMenuItem.setVisibility(View.GONE);\n"
              "        }")

# 19. message selection bar floats: a rounded, inset capsule instead of a square full-width strip
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/ActionBar/ActionBar.java",
              "    private ActionBarMenu actionMode;",
              "    private ActionBarMenu actionMode;\n    private boolean actionModeFloating;")
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/ActionBar/ActionBar.java",
              "    public ActionBarMenu createActionMode(boolean needTop, String tag) {",
              "    public void setActionModeFloating(boolean floating) {\n"
              "        actionModeFloating = floating;\n"
              "    }\n\n"
              "    public ActionBarMenu createActionMode(boolean needTop, String tag) {")
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/ActionBar/ActionBar.java",
              "        actionMode.setLayoutParams(layoutParams);\n        actionMode.setVisibility(INVISIBLE);",
              "        actionMode.setLayoutParams(layoutParams);\n"
              "        if (actionModeFloating) {\n"
              "            layoutParams.leftMargin = AndroidUtilities.dp(8);\n"
              "            layoutParams.rightMargin = AndroidUtilities.dp(8);\n"
              "            actionMode.setLayoutParams(layoutParams);\n"
              "            actionMode.setClipToOutline(true);\n"
              "            actionMode.setOutlineProvider(new android.view.ViewOutlineProvider() {\n"
              "                @Override\n"
              "                public void getOutline(View view, android.graphics.Outline outline) {\n"
              "                    outline.setRoundRect(0, 0, view.getWidth(), view.getHeight(), AndroidUtilities.dp(18));\n"
              "                }\n"
              "            });\n"
              "        }\n"
              "        actionMode.setVisibility(INVISIBLE);")
replace_exact(CHAT,
              "    private void createActionMode() {\n"
              "        if (selectedMessagesCountTextView != null || getContext() == null) {\n"
              "            return;\n"
              "        }\n"
              "        final ActionBarMenu actionMode = actionBar.createActionMode();",
              "    private void createActionMode() {\n"
              "        if (selectedMessagesCountTextView != null || getContext() == null) {\n"
              "            return;\n"
              "        }\n"
              "        if (actionBar != null) {\n"
              "            actionBar.setActionModeFloating(true);\n"
              "        }\n"
              "        final ActionBarMenu actionMode = actionBar.createActionMode();")

# 20. keep the Xtel name in the top bar during status overlays: show a glyph (rotating dots
#     for Updating/Connecting/Waiting, a shield for Connecting to Proxy) instead of replacing the
#     title text with "Updating"/"Connecting to Proxy"
ACTIONBAR = "TMessagesProj/src/main/java/org/telegram/ui/ActionBar/ActionBar.java"
replace_exact(ACTIONBAR,
              "        CharSequence textToSet = title != null ? LocaleController.getString(title, titleId) : lastTitle;\n"
              "        Drawable rightDrawableToSet = title != null ? null : lastRightDrawable;\n"
              "        boolean ellipsize = false;\n"
              "        if (title != null) {\n",
              "        boolean xtelStatusOverlay = title != null && (titleId == R.string.Updating || titleId == R.string.Connecting || titleId == R.string.WaitingForNetwork || titleId == R.string.ConnectingToProxyWithDots);\n"
              "        CharSequence textToSet;\n"
              "        Drawable rightDrawableToSet;\n"
              "        boolean ellipsize = false;\n"
              "        if (xtelStatusOverlay) {\n"
              "            textToSet = lastTitle;\n"
              "            if (titleId == R.string.ConnectingToProxyWithDots) {\n"
              "                rightDrawableToSet = org.telegram.ui.Components.XtelStatusDrawable.proxyShield();\n"
              "            } else {\n"
              "                rightDrawableToSet = org.telegram.ui.Components.XtelStatusDrawable.spinner();\n"
              "            }\n"
              "        } else if (title != null) {\n"
              "            textToSet = LocaleController.getString(title, titleId);\n"
              "            rightDrawableToSet = null;\n"
              "        } else {\n"
              "            textToSet = lastTitle;\n"
              "            rightDrawableToSet = lastRightDrawable;\n"
              "        }\n"
              "        if (title != null && !xtelStatusOverlay) {\n")
print("ok  item 12: Xtel name stays in top bar during status overlays")

# 21. Xtel settings page: a dedicated BaseFragment for Xtel-specific options (stock settings untouched)
shutil.copy(os.path.join(FILES, "XtelSettingsActivity.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "XtelSettingsActivity.java"))
print("ok  XtelSettingsActivity.java added")

# 22. Xtel Settings row inside stock SettingsActivity (id 100) + handler
SETTINGS_ACTIVITY = "TMessagesProj/src/main/java/org/telegram/ui/SettingsActivity.java"
replace_exact(SETTINGS_ACTIVITY,
              "        items.add(SettingCell.Factory.of(10, IconBackgroundColors.PURPLE.top, IconBackgroundColors.PURPLE.bottom, R.drawable.settings_language, getString(R.string.SettingsLanguage), LocaleController.getCurrentLanguageName()));\n",
              "        items.add(SettingCell.Factory.of(10, IconBackgroundColors.PURPLE.top, IconBackgroundColors.PURPLE.bottom, R.drawable.settings_language, getString(R.string.SettingsLanguage), LocaleController.getCurrentLanguageName()));\n"
              "        items.add(SettingCell.Factory.of(100, 0xffe91e78, 0xffd1146a, R.drawable.xtel_menu_settings, getString(R.string.XtelSettings), getString(R.string.XtelSettingsInfo)));\n")
replace_exact(SETTINGS_ACTIVITY,
              "            case 10:\n                presentSettingFragment(new LanguageSelectActivity());\n                break;\n",
              "            case 10:\n                presentSettingFragment(new LanguageSelectActivity());\n                break;\n            case 100:\n                presentSettingFragment(new XtelSettingsActivity());\n                break;\n")

# 23. B4: Select All action in the message selection bar
# 23a. new id constant (74 is free in this upstream)
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java",
              "    private final static int remove_fee = 71;\n",
              "    private final static int remove_fee = 71;\n    private final static int xtel_select_all = 74;\n")
# 23b. copy the icon
shutil.copy(os.path.join(FILES, "xtel_select_all.xml"),
            os.path.join(path("TMessagesProj", "src", "main", "res", "drawable"), "xtel_select_all.xml"))
print("ok  xtel_select_all.xml added")
# 23c. add the item in both branches of createActionMode
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java",
              "            actionModeViews.add(actionMode.addItemWithWidth(copy, R.drawable.msg_copy, dp(48), LocaleController.getString(R.string.Copy)));\n            if (!isSavedMessages && getDialogId() != UserObject.VERIFY) {",
              "            actionModeViews.add(actionMode.addItemWithWidth(copy, R.drawable.msg_copy, dp(48), LocaleController.getString(R.string.Copy)));\n            actionModeViews.add(actionMode.addItemWithWidth(xtel_select_all, R.drawable.xtel_select_all, dp(48), LocaleController.getString(R.string.SelectAll)));\n            if (!isSavedMessages && getDialogId() != UserObject.VERIFY) {")
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java",
              "            actionModeViews.add(actionMode.addItemWithWidth(copy, R.drawable.msg_copy, dp(48), LocaleController.getString(R.string.Copy)));\n            actionModeViews.add(actionMode.addItemWithWidth(delete, R.drawable.msg_delete, dp(48), LocaleController.getString(R.string.Delete)));\n        }",
              "            actionModeViews.add(actionMode.addItemWithWidth(copy, R.drawable.msg_copy, dp(48), LocaleController.getString(R.string.Copy)));\n            actionModeViews.add(actionMode.addItemWithWidth(xtel_select_all, R.drawable.xtel_select_all, dp(48), LocaleController.getString(R.string.SelectAll)));\n            actionModeViews.add(actionMode.addItemWithWidth(delete, R.drawable.msg_delete, dp(48), LocaleController.getString(R.string.Delete)));\n        }")
# 23d. handle the click: select every loaded message (respecting the 100 cap)
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java",
              "                } else if (id == copy) {\n",
              "                } else if (id == xtel_select_all) {\n"
              "                    for (int _i = 0; _i < messages.size(); _i++) {\n"
              "                        MessageObject _mo = messages.get(_i);\n"
              "                        if (_mo == null) continue;\n"
              "                        if (selectedMessagesIds[0].size() + selectedMessagesIds[1].size() >= 100) break;\n"
              "                        if (selectedMessagesIds[_mo.getDialogId() == dialog_id ? 0 : 1].indexOfKey(_mo.getId()) < 0) {\n"
              "                            addToSelectedMessages(_mo, false);\n"
              "                        }\n"
              "                    }\n"
              "                } else if (id == copy) {\n")

# 24. B7: make the default app-icon alias explicit so it never resolves to a blank icon
MANIFEST = "TMessagesProj/src/main/AndroidManifest.xml"
replace_exact(MANIFEST,
              '            android:name="org.telegram.messenger.DefaultIcon"\n            android:targetActivity="org.telegram.ui.LaunchActivity"\n            android:exported="true">',
              '            android:name="org.telegram.messenger.DefaultIcon"\n            android:targetActivity="org.telegram.ui.LaunchActivity"\n            android:icon="@mipmap/ic_launcher"\n            android:roundIcon="@mipmap/ic_launcher_round"\n            android:label="@string/AppName"\n            android:exported="true">')

# 25. string resources for the new pages
STRINGS = "TMessagesProj/src/main/res/values/strings.xml"
replace_exact(STRINGS,
              '    <string name="Settings">Settings</string>\n',
              '    <string name="Settings">Settings</string>\n'
              '    <string name="XtelSettings">Xtel Settings</string>\n'
              '    <string name="XtelSettingsInfo">Xtel-specific options</string>\n'
              '    <string name="XtelWallet">Wallet</string>\n'
              '    <string name="XtelChatFoldersMenu">Chat Folders</string>\n'
              '    <string name="XtelFullWidthMessages">Full-width messages</string>\n'
              '    <string name="XtelFullWidthMessagesInfo">Every message - text, photo, video, file or link - takes the whole chat width. Turn it off to go back to Telegram bubble widths.</string>\n'
              '    <string name="XtelGhostMode">Ghost Mode</string>\n')

# 26. R1 / defect D1: after the permanent search box was removed, five more places still reserved the
# full SEARCH_FIELD_HEIGHT and kept an empty strip under the top bar (filter tabs pushed down, list content
# translated up so the first chat row sat behind the bar). They now follow the real search animation, so with
# search closed the freed height becomes usable list space and everything sits right under the action bar.
replace_exact(DIALOGS,
              "    private int getMaxScrollYOffset() {",
              "    private int getSearchFieldHeightDp() {\n"
              "        return (int) (dp(SEARCH_FIELD_HEIGHT) * animatorSearchVisible.getFloatValue());\n"
              "    }\n\n"
              "    private int getMaxScrollYOffset() {")
replace_exact(DIALOGS,
              "                dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + dp(SEARCH_FIELD_HEIGHT) + scrollYOffset,\n"
              "                progressToActionMode * (dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + dp(SEARCH_FIELD_HEIGHT))",
              "                dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + getSearchFieldHeightDp() + scrollYOffset,\n"
              "                progressToActionMode * (dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + getSearchFieldHeightDp())")
replace_exact(DIALOGS,
              "                addH += dp(SEARCH_FIELD_HEIGHT);",
              "                addH += getSearchFieldHeightDp();")
replace_exact(DIALOGS,
              "                        h += dp(SEARCH_FIELD_HEIGHT);",
              "                        h += getSearchFieldHeightDp();")
replace_exact(DIALOGS,
              "                        childTop += dp(SEARCH_FIELD_HEIGHT);",
              "                        childTop += getSearchFieldHeightDp();")
replace_exact(DIALOGS,
              "                    childTop += dp(SEARCH_FIELD_HEIGHT);",
              "                    childTop += getSearchFieldHeightDp();")
print("ok  R1: freed search-box height everywhere (no empty strip, first row under the bar)")

# 27. R1 follow-up / defect D1: the last places in the scroll math still used the constant 48dp strip even
# though the search field is closed. They now read the live search animation, so translateListHeight,
# scrollAdditionalOffset, canScrollDy, maxScrollYOffset, the action bar full height and the blur/tab offsets all
# agree with the bar and no dead space is left above the first chat row.
replace_exact(DIALOGS,
              "    private int getMaxScrollYOffset() {\n"
              "        final int searchPart = fragmentSearchField != null && fragmentSearchField.getVisibility() == View.VISIBLE ? dp(SEARCH_FIELD_HEIGHT) : 0;\n"
              "        if (hasStories) {\n"
              "            return dp(DialogStoriesCell.HEIGHT_IN_DP) + searchPart;\n"
              "        } else {\n"
              "            return searchPart;\n"
              "        }\n"
              "    }",
              "    private int getMaxScrollYOffset() {\n"
              "        if (hasStories) {\n"
              "            return dp(DialogStoriesCell.HEIGHT_IN_DP) + getSearchFieldHeightDp();\n"
              "        } else {\n"
              "            return getSearchFieldHeightDp();\n"
              "        }\n"
              "    }")
replace_exact(DIALOGS,
              "            h += dp(SEARCH_FIELD_HEIGHT) * (1f - progressToActionMode) * (1f - searchAnimationProgress) * (1f - rightSlidingProgress);",
              "            h += getSearchFieldHeightDp() * (1f - progressToActionMode) * (1f - searchAnimationProgress) * (1f - rightSlidingProgress);")
replace_exact(DIALOGS,
              "                                int canScrollDy = -(view.getTop() - pTop) + viewsH;\n"
              "                                if (!rightSlidingDialogContainer.hasFragment() && !(actionBar != null && actionBar.isActionModeShowed())) {\n"
              "                                    canScrollDy -= dp(SEARCH_FIELD_HEIGHT);\n"
              "                                }",
              "                                int canScrollDy = -(view.getTop() - pTop) + viewsH;\n"
              "                                if (!rightSlidingDialogContainer.hasFragment() && !(actionBar != null && actionBar.isActionModeShowed())) {\n"
              "                                    canScrollDy -= getSearchFieldHeightDp();\n"
              "                                }")
replace_exact(DIALOGS,
              "                                    canScrollDy += dp(SEARCH_FIELD_HEIGHT);",
              "                                    canScrollDy += getSearchFieldHeightDp();")
replace_exact(DIALOGS,
              "                            if (!(filterTabsView != null && filterTabsView.getVisibility() == View.VISIBLE && animatorFilterTabsVisible.getValue())) {\n"
              "                                maxScrollYOffset = dp(SEARCH_FIELD_HEIGHT);\n"
              "                            }",
              "                            if (!(filterTabsView != null && filterTabsView.getVisibility() == View.VISIBLE && animatorFilterTabsVisible.getValue())) {\n"
              "                                maxScrollYOffset = getSearchFieldHeightDp();\n"
              "                            }")
replace_exact(DIALOGS,
              "        translateListHeight = Math.max(0, dp((hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + SEARCH_FIELD_HEIGHT) + scrollYOffset);",
              "        translateListHeight = Math.max(0, dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + getSearchFieldHeightDp() + scrollYOffset);",
              count=2)
replace_exact(DIALOGS,
              "                scrollAdditionalOffset = -(dp((hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + SEARCH_FIELD_HEIGHT) - finalTranslateListHeight);",
              "                scrollAdditionalOffset = -(dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + getSearchFieldHeightDp() - finalTranslateListHeight);")
replace_exact(DIALOGS,
              "                    scrollAdditionalOffset = dp((hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + SEARCH_FIELD_HEIGHT) - finalTranslateListHeight;",
              "                    scrollAdditionalOffset = dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0) + getSearchFieldHeightDp() - finalTranslateListHeight;")
replace_exact(DIALOGS,
              "                    (dp(SEARCH_FIELD_HEIGHT))\n",
              "                    getSearchFieldHeightDp()\n")
replace_exact(DIALOGS,
              "                + dp(DialogsActivity.SEARCH_FIELD_HEIGHT)\n",
              "                + getSearchFieldHeightDp()\n")
print("ok  R1-done: scroll math follows the real search height (translateListHeight, scrollAdditionalOffset, canScrollDy, maxScrollYOffset)")

# 28. R2 / defect D2: after the accent colors are computed, any colour that is still a blue/cyan accent in
# the active table (day or night theme, and therefore every dialog and permission popup that uses a theme key)
# is replaced by the same shade in the Xtel pink hue. Saturation and brightness are kept, so light blues become
# light pinks and dark blues dark pinks instead of everything turning one flat colour.
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/ActionBar/Theme.java",
              "        applyCalculatedArticleCodeColors(currentColorsNoAccent, colors, currentTheme.isDark());\n"
              "        shouldDrawGradientIcons = gradientIcons;\n"
              "        currentColors = colors;",
              "        applyCalculatedArticleCodeColors(currentColorsNoAccent, colors, currentTheme.isDark());\n"
              "        xtelPinkifyBlueAccents(colors);\n"
              "        shouldDrawGradientIcons = gradientIcons;\n"
              "        currentColors = colors;")
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/ActionBar/Theme.java",
              "    public static boolean hasHue(int color) {",
              "    /** @return the same shade with the blue/cyan hue replaced by the Xtel pink, or the colour unchanged. */\n"
              "    public static int xtelPinkifyColor(int color) {\n"
              "        final int alpha = color >>> 24;\n"
              "        if (alpha < 0x18) {\n"
              "            return color;\n"
              "        }\n"
              "        final float[] hsv = getTempHsv(5);\n"
              "        Color.colorToHSV(color, hsv);\n"
              "        if (hsv[1] < 0.08f || hsv[2] < 0.12f || hsv[0] < 175f || hsv[0] > 275f) {\n"
              "            return color;\n"
              "        }\n"
              "        hsv[0] = 338f;\n"
              "        return Color.HSVToColor(alpha, hsv);\n"
              "    }\n\n"
              "    /** Xtel: no blue accent survives in the active theme table. */\n"
              "    private static void xtelPinkifyBlueAccents(SparseIntArray colors) {\n"
              "        for (int i = 0; i < colors.size(); i++) {\n"
              "            final int color = colors.valueAt(i);\n"
              "            final int pink = xtelPinkifyColor(color);\n"
              "            if (pink != color) {\n"
              "                colors.setValueAt(i, pink);\n"
              "            }\n"
              "        }\n"
              "    }\n\n"
              "    public static boolean hasHue(int color) {")
print("ok  R2: every leftover blue accent in the active theme table becomes the brand pink")

# 29. the status glyph drawable used by item 12
shutil.copy(os.path.join(FILES, "XtelStatusDrawable.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelStatusDrawable.java"))
print("ok  XtelStatusDrawable.java added")

# 30. item 21: the launch splash showed Telegram's blue paper-plane logo on the white page, which is the
# first thing seen when the app is fully closed. It now draws the Xtel mark (pink disc + white plane) on
# both the light and the dark splash (the icon is 320dp, the same size Telegram reserved, so nothing moves).
SPLASH_SRC = os.path.join(FILES, "splash", "xtel_splash_320.xml")
if not os.path.isfile(SPLASH_SRC):
    sys.exit(f"PATCH FAILED: missing {SPLASH_SRC}")
shutil.copy(SPLASH_SRC, os.path.join(RES, "drawable", "xtel_splash_320.xml"))
for rel in ("TMessagesProj/src/main/res/values-v31/styles.xml", "TMessagesProj/src/main/res/values-night/styles.xml"):
    replace_exact(rel, "<item name=\"android:windowSplashScreenAnimatedIcon\">@drawable/tg_splash_320</item>",
                  "<item name=\"android:windowSplashScreenAnimatedIcon\">@drawable/xtel_splash_320</item>")
print("ok  item 21: Xtel splash icon on the light and dark launch screen")

# 31. B5 / item 9: full-width messages. Every bubble - text, caption, link preview, file, photo, video -
#     spans the chat row, and all of them take their width from XtelFullWidth: one row, one bubble width,
#     one text width. Off by default and switched from Xtel Settings, so stock Telegram bubbles stay one
#     tap away.
shutil.copy(os.path.join(FILES, "XtelFullWidth.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelFullWidth.java"))
print("ok  XtelFullWidth.java added")

MESSAGE_OBJECT = "TMessagesProj/src/main/java/org/telegram/messenger/MessageObject.java"
replace_exact(MESSAGE_OBJECT,
              "    private boolean generatedWithCompactMode;\n",
              "    private boolean generatedWithCompactMode;\n    private boolean generatedWithXtelFullWidth;\n")
replace_exact(MESSAGE_OBJECT,
              "|| generatedWithCompactMode != isCompactMode()) {\n",
              "|| generatedWithCompactMode != isCompactMode() || generatedWithXtelFullWidth != org.telegram.ui.Components.XtelFullWidth.isEnabled()) {\n")
replace_exact(MESSAGE_OBJECT,
              "        generatedWithCompactMode = isCompactMode();\n"
              "        // compact mode: incoming messages span the whole chat with 16dp on each side\n",
              "        generatedWithCompactMode = isCompactMode();\n"
              "        generatedWithXtelFullWidth = org.telegram.ui.Components.XtelFullWidth.isEnabled();\n"
              "        if (generatedWithXtelFullWidth) {\n"
              "            // Xtel item 9: text wraps at the width a full-width bubble leaves inside itself, and that\n"
              "            // number comes from XtelFullWidth - the same class ChatMessageCell asks for the bubble\n"
              "            // width - so a message can never be measured with two different formulas (that mismatch\n"
              "            // pushed text out of its bubble, most visibly in a split-screen window).\n"
              "            final boolean xfIncoming = !isOutOwner();\n"
              "            final boolean xfAvatar = xfIncoming && messageOwner != null && !messageOwner.isThreadMessage && needDrawAvatarInternal();\n"
              "            final int xfInset = org.telegram.ui.Components.XtelFullWidth.insetDp(xfIncoming, sideMenuEnabled, xfAvatar);\n"
              "            return org.telegram.ui.Components.XtelFullWidth.textWidth(getParentWidth(), xfInset);\n"
              "        }\n"
              "        // compact mode: incoming messages span the whole chat with 16dp on each side\n")
print("ok  item 9: message text wraps at the width one full-width bubble leaves")

CELL = "TMessagesProj/src/main/java/org/telegram/ui/Cells/ChatMessageCell.java"
replace_exact(CELL,
              "                if (isCompactIn()) {\n"
              "                    // matches MessageObject#getMaxMessageTextWidth: full chat width minus 16dp on each side\n"
              "                    maxWidth = getCompactContentWidth();\n"
              "                }\n",
              "                if (isCompactIn()) {\n"
              "                    // matches MessageObject#getMaxMessageTextWidth: full chat width minus 16dp on each side\n"
              "                    maxWidth = getCompactContentWidth();\n"
              "                }\n"
              "                if (org.telegram.ui.Components.XtelFullWidth.isEnabled()) {\n"
              "                    // item 9: the text gets the inside of a full-width bubble, from the same class the\n"
              "                    // bubble width comes from, so it can never be drawn past the bubble's edge\n"
              "                    maxWidth = getXtelFullWidthTextWidth();\n"
              "                }\n")
print("ok  item 9: text is measured inside the bubble")

replace_exact(CELL,
              "                        photoHeight = h;\n"
              "                        photoWidth = w;\n"
              "                        currentCaption = messageObject.caption;\n",
              "                        photoHeight = h;\n"
              "                        photoWidth = w;\n"
              "                        currentCaption = messageObject.caption;\n"
              "\n"
              "                        if (org.telegram.ui.Components.XtelFullWidth.isEnabled() && currentMessagesGroup == null && messageObject.type != MessageObject.TYPE_ROUND_VIDEO) {\n"
              "                            // item 9: a photo or a video fills the row using the width one bubble leaves\n"
              "                            // for its picture, and keeps its own ratio, so it is never stretched. A picture\n"
              "                            // too tall for the row keeps its height and gets narrower instead: a wide bubble\n"
              "                            // around a thin picture is what looked broken before.\n"
              "                            final int xfMediaWidth = getXtelFullWidthBubble() - dp(8);\n"
              "                            if (photoWidth > 0 && photoHeight > 0 && photoWidth != xfMediaWidth) {\n"
              "                                final int xfMaxHeight = Math.max(dp(120), Math.min((int) (xfMediaWidth * 1.25f), AndroidUtilities.displaySize.y * 3 / 5));\n"
              "                                int xfWidth = xfMediaWidth;\n"
              "                                int xfHeight = Math.round(photoHeight * (xfMediaWidth / (float) photoWidth));\n"
              "                                if (xfHeight > xfMaxHeight) {\n"
              "                                    xfHeight = xfMaxHeight;\n"
              "                                    xfWidth = Math.round(xfMaxHeight * (photoWidth / (float) photoHeight));\n"
              "                                }\n"
              "                                photoWidth = xfWidth;\n"
              "                                photoHeight = xfHeight;\n"
              "                            }\n"
              "                        }\n")
print("ok  item 9: photos and videos fill the row and keep their ratio")

replace_exact(CELL,
              "    int getCompactContentWidth() {\n"
              "        return (AndroidUtilities.isTablet() ? AndroidUtilities.getMinTabletSide() : getParentWidth()) - dp(MessageObject.COMPACT_IN_HORIZONTAL_PADDING * 2) - getCompactSideMenuWidth();\n"
              "    }\n",
              "    int getCompactContentWidth() {\n"
              "        return (AndroidUtilities.isTablet() ? AndroidUtilities.getMinTabletSide() : getParentWidth()) - dp(MessageObject.COMPACT_IN_HORIZONTAL_PADDING * 2) - getCompactSideMenuWidth();\n"
              "    }\n\n"
              "    /**\n"
              "     * Xtel item 9: the column an incoming bubble starts after, exactly as getBackgroundDrawableLeft()\n"
              "     * reserves it - the topics menu, or the avatar in a chat that draws one.\n"
              "     */\n"
              "    private int getXtelFullWidthInset() {\n"
              "        if (currentMessageObject == null || currentMessageObject.isOutOwner()) {\n"
              "            return 0;\n"
              "        }\n"
              "        if (isSideMenuLeftMargin()) {\n"
              "            return ChatActivity.SIDE_MENU_WIDTH;\n"
              "        }\n"
              "        final boolean avatarColumn = currentMessageObject.messageOwner != null && !currentMessageObject.messageOwner.isThreadMessage && currentMessageObject.needDrawAvatarInternal();\n"
              "        return avatarColumn ? org.telegram.ui.Components.XtelFullWidth.AVATAR_DP : 0;\n"
              "    }\n\n"
              "    /** Xtel item 9: the backgroundWidth that draws the bubble across the chat row. */\n"
              "    public int getXtelFullWidthTarget() {\n"
              "        return org.telegram.ui.Components.XtelFullWidth.backgroundWidth(getParentWidth(), getXtelFullWidthInset(), mediaBackground);\n"
              "    }\n\n"
              "    /** Xtel item 9: the width of the bubble itself, for media that adds its own 8dp inside it. */\n"
              "    public int getXtelFullWidthBubble() {\n"
              "        return org.telegram.ui.Components.XtelFullWidth.bubbleWidth(getParentWidth(), getXtelFullWidthInset());\n"
              "    }\n\n"
              "    /** Xtel item 9: the width a text layout gets inside that bubble. */\n"
              "    public int getXtelFullWidthTextWidth() {\n"
              "        return org.telegram.ui.Components.XtelFullWidth.textWidth(getParentWidth(), getXtelFullWidthInset());\n"
              "    }\n\n"
              "    private void applyXtelFullWidthWidth() {\n"
              "        if (!org.telegram.ui.Components.XtelFullWidth.isEnabled() || currentMessageObject == null) {\n"
              "            return;\n"
              "        }\n"
              "        if (currentMessagesGroup != null || currentPosition != null || isCompactIn()) {\n"
              "            return;\n"
              "        }\n"
              "        if (currentMessageObject.isAnyKindOfSticker() || currentMessageObject.type == MessageObject.TYPE_ROUND_VIDEO || currentMessageObject.isExpiredStory()) {\n"
              "            return;\n"
              "        }\n"
              "        if (!drawBackground && !mediaBackground) {\n"
              "            return;\n"
              "        }\n"
              "        backgroundWidth = getXtelFullWidthTarget();\n"
              "    }\n\n"
              "    /**\n"
              "     * Xtel item 9: one bubble width for the whole chat, so text, files and links line up on both edges\n"
              "     * whatever their length. The width and the ceiling both come from XtelFullWidth, and no bubble is\n"
              "     * ever measured past the row, so a narrow window or the topics column cannot push it off the chat.\n"
              "     */\n"
              "    private void applyXtelFullWidth() {\n"
              "        if (!org.telegram.ui.Components.XtelFullWidth.isEnabled() || currentMessageObject == null) {\n"
              "            return;\n"
              "        }\n"
              "        // albums keep their grid, round videos and stickers keep their square\n"
              "        if (currentMessagesGroup != null || currentPosition != null) {\n"
              "            return;\n"
              "        }\n"
              "        if (currentMessageObject.isAnyKindOfSticker() || currentMessageObject.type == MessageObject.TYPE_ROUND_VIDEO || currentMessageObject.isExpiredStory()) {\n"
              "            return;\n"
              "        }\n"
              "        if (!drawBackground && !mediaBackground) {\n"
              "            return;\n"
              "        }\n"
              "        applyXtelFullWidthWidth();\n"
              "        if (availableTimeWidth > dp(60)) {\n"
              "            availableTimeWidth = Math.max(dp(60), Math.min(availableTimeWidth, getXtelFullWidthTextWidth()));\n"
              "        }\n"
              "    }\n")
print("ok  item 9: every bubble is measured to one full row width")

replace_exact(CELL,
              "        highlightCaptionToSetStart = highlightCaptionToSetEnd = -1;\n\n        updateFlagSecure();\n    }\n\n    public void checkPollFileState() {\n",
              "        highlightCaptionToSetStart = highlightCaptionToSetEnd = -1;\n\n        applyXtelFullWidth();\n        updateFlagSecure();\n    }\n\n    public void checkPollFileState() {\n")
print("ok  item 9: one width applied to every bubble")

# 32. B8 / items 4 and 22: the ready-made chat folders. Telegram's own "add folder" flow only offers an empty
# folder, and the server's filter flags only describe users/groups/channels/bots. So seven presets are offered
# above the server's suggestions, one tap creates a real folder with TL_messages_updateDialogFilter, and the
# three folders the server cannot express (supergroups, favourites, owner) are narrowed on the device in
# DialogFilter.includesDialog, which every folder membership check in the app already goes through.
shutil.copy(os.path.join(FILES, "XtelChatFolders.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "messenger", "XtelChatFolders.java"))
print("ok  XtelChatFolders.java added")

replace_exact("TMessagesProj/src/main/java/org/telegram/ui/FiltersSetupActivity.java",
              "import org.telegram.messenger.UserConfig;\n",
              "import org.telegram.messenger.UserConfig;\nimport org.telegram.messenger.XtelChatFolders;\n")

replace_exact("TMessagesProj/src/main/java/org/telegram/ui/FiltersSetupActivity.java",
              "        ArrayList<MessagesController.DialogFilter> dialogFilters = getMessagesController().getDialogFilters();\n        items.add(ItemInner.asHint());\n",
              "        ArrayList<MessagesController.DialogFilter> dialogFilters = getMessagesController().getDialogFilters();\n"
              "        items.add(ItemInner.asHint());\n"
              "        // Xtel item 4: the ready-made folders, one tap each, above the server's own suggestions\n"
              "        ArrayList<TLRPC.TL_dialogFilterSuggested> xtelPresets = XtelChatFolders.suggestions(currentAccount);\n"
              "        if (!xtelPresets.isEmpty() && dialogFilters.size() < getMessagesController().config.dialogFiltersLimitPremium.get()) {\n"
              "            int start = items.size();\n"
              "            items.add(ItemInner.asHeader(LocaleController.getString(R.string.XtelReadyFolders)));\n"
              "            for (int i = 0; i < xtelPresets.size(); ++i) {\n"
              "                items.add(ItemInner.asSuggested(xtelPresets.get(i)));\n"
              "            }\n"
              "            if (listView != null) listView.forcedSections.add(AndroidUtilities.pack(start, items.size() - 1));\n"
              "            items.add(ItemInner.asShadow(LocaleController.getString(R.string.XtelReadyFoldersInfo)));\n"
              "        }\n")

replace_exact("TMessagesProj/src/main/java/org/telegram/ui/FiltersSetupActivity.java",
              "                        FilterCreateActivity.saveFilterToServer(filter, filter.flags, filter.name, filter.entities, filter.title_noanimate, filter.color, filter.alwaysShow, filter.neverShow, filter.pinnedDialogs, true, true, true, true, true, FiltersSetupActivity.this, () -> {\n",
              "                        XtelChatFolders.rememberPreset(currentAccount, filter.id, filter.name, XtelChatFolders.presetOf(suggested));\n"
              "                        FilterCreateActivity.saveFilterToServer(filter, filter.flags, filter.name, filter.entities, filter.title_noanimate, filter.color, filter.alwaysShow, filter.neverShow, filter.pinnedDialogs, true, true, true, true, true, FiltersSetupActivity.this, () -> {\n")
print("ok  B8: the Folders screen offers the seven ready-made folders")

replace_exact("TMessagesProj/src/main/java/org/telegram/messenger/MessagesController.java",
              "        /** ignoreRead: skip the exclude_read check (a read dialog kept in the list while it is open) */\n"
              "        public boolean includesDialog(AccountInstance accountInstance, long dialogId, TLRPC.Dialog d, boolean ignoreRead) {\n"
              "            if (accountInstance.getMessagesController().isNewsOnlyDialog(dialogId)) return false;\n",
              "        /** ignoreRead: skip the exclude_read check (a read dialog kept in the list while it is open) */\n"
              "        public boolean includesDialog(AccountInstance accountInstance, long dialogId, TLRPC.Dialog d, boolean ignoreRead) {\n"
              "            // Xtel ready-made folders: supergroups, favourites and owner are narrowed here, every other\n"
              "            // folder answers true at once so the server's own rules stay exactly as they were\n"
              "            return includesDialogIgnoringPreset(accountInstance, dialogId, d, ignoreRead)\n"
              "                    && XtelChatFolders.allows(accountInstance, this, dialogId, d);\n"
              "        }\n"
              "\n"
              "        private boolean includesDialogIgnoringPreset(AccountInstance accountInstance, long dialogId, TLRPC.Dialog d, boolean ignoreRead) {\n"
              "            if (accountInstance.getMessagesController().isNewsOnlyDialog(dialogId)) return false;\n")
print("ok  B8: one membership check for every folder, preset narrowing on the device")

replace_exact(STRINGS,
              '    <string name="XtelGhostMode">Ghost Mode</string>\n',
              '    <string name="XtelGhostMode">Ghost Mode</string>\n'
              '    <string name="XtelReadyFolders">Ready-made folders</string>\n'
              '    <string name="XtelReadyFoldersInfo">Tap Add to create the folder on your account. Supergroups, Favourites and Owner are narrowed on the device, because Telegram folders only know users, groups, channels and bots; their unread badge still follows the wider server folder.</string>\n')
print("ok  B8: strings for the ready-made folders section")

# 33. B8 part 2 / item 4: the second half of the chat folders work, from the screenshots the user sent.
#     (a) every folder gets its own sort mode: "More & Last Seen" (unread first) or Telegram's own "newest
#         message", chosen from the folder's menu and stored on the device - so a read chat no longer jumps to
#         the top of the list when a message arrives;
#     (b) the list is anchored while it reloads, so the row under the finger stays where it is;
#     (c) the folder strip shows one glyph per folder (Plus Messenger's look) and the name of the open folder is
#         written in the top bar, which keeps a phone with many folders to a single row. Long-press still reorders.
replace_exact("TMessagesProj/src/main/java/org/telegram/messenger/MessagesController.java",
              "                            // the \"Show Unread\" mode drops read dialogs at the end, once the community lists are built\n"
              "                            dialogs.add(d);\n"
              "                        }\n"
              "                    }\n"
              "                }\n",
              "                            // the \"Show Unread\" mode drops read dialogs at the end, once the community lists are built\n"
              "                            dialogs.add(d);\n"
              "                        }\n"
              "                    }\n"
              "                }\n"
              "                // Xtel PDF-03: sort once, after this folder's full dialog set has been collected.\n"
              "                XtelChatFolders.sortDialogs(currentAccount, sortingDialogFilter, dialogs);\n"
              "            }\n")
print("ok  PDF-03: stable per-folder visit-frequency sort after collection")

replace_exact(DIALOGS,
              "import org.telegram.messenger.XiaomiUtilities;\n",
              "import org.telegram.messenger.XiaomiUtilities;\nimport org.telegram.messenger.XtelChatFolders;\n")
replace_exact(DIALOGS,
              "import org.telegram.messenger.XtelChatFolders;\n",
              "import org.telegram.messenger.XtelChatFolders;\nimport android.text.style.RelativeSizeSpan;\n")
replace_exact(DIALOGS,
              "    private FilterTabsView filterTabsView;\n",
              "    private FilterTabsView filterTabsView;\n    /** Xtel item 4: the brand title of the chats screen, put back when the All chats tab is open */\n    private CharSequence xtelBrandTitle;\n")
replace_exact(DIALOGS,
              "                SpannableStringBuilder ssb = new SpannableStringBuilder(getString(R.string.AppName));\n",
              "                SpannableStringBuilder ssb = new SpannableStringBuilder(getString(R.string.AppName));\n"
              "                xtelBrandTitle = ssb;\n")
replace_exact(DIALOGS,
              "                filterTabsView.removeTabs();\n"
              "                for (int a = 0, N = filters.size(); a < N; a++) {\n",
              "                filterTabsView.removeTabs();\n"
              "                // Xtel item 4: the icon-only strip - the tab draws the folder glyph and its counter only, while\n"
              "                // the whole folder name stays on the tab (screen reader, edit mode) and in the top bar\n"
              "                final boolean xtelIconTabs = XtelChatFolders.iconTabs(currentAccount);\n"
              "                for (int a = 0, N = filters.size(); a < N; a++) {\n")
replace_exact(DIALOGS,
              "                        filterTabsView.addTab(a, 0, LocaleController.getString(R.string.FilterAllChats), null, false, true, filters.get(a).locked);\n",
              "                        filterTabsView.addTab(a, 0, LocaleController.getString(R.string.FilterAllChats), null, false, true, filters.get(a).locked);\n")
replace_exact(DIALOGS,
              "                        filterTabsView.addTab(a, filter.localId, filter.name, filter.entities, filter.title_noanimate, false, filters.get(a).locked);\n",
              "                        filterTabsView.addTab(a, filter.localId, filter.name, filter.entities, filter.title_noanimate, false, filters.get(a).locked);\n")
replace_exact(DIALOGS,
              "                filterTabsView.finishAddingTabs(animatedUpdateItems);\n",
              "                filterTabsView.finishAddingTabs(animatedUpdateItems);\n"
              "                updateXtelFolderTitle();\n")
replace_exact(DIALOGS,
              "        viewPages[a].dialogsAdapter.setDialogsType(viewPages[a].dialogsType);\n",
              "        viewPages[a].dialogsAdapter.setDialogsType(viewPages[a].dialogsType);\n"
              "        updateXtelFolderTitle();\n")
replace_exact(DIALOGS,
              "    private void updateFilterTabs(boolean force, boolean animated) {\n",
              "    /**\n"
              "     * Xtel item 4: with the icon-only strip the open folder's name is written where the Xtel title sits, and\n"
              "     * the brand title comes back on All chats. Nothing else on the screen changes, so the strip keeps its\n"
              "     * place, its counters and its long-press reorder.\n"
              "     */\n"
              "    private void updateXtelFolderTitle() {\n"
              "        if (actionBar == null || viewPages == null || filterTabsView == null) {\n"
              "            return;\n"
              "        }\n"
              "        if (folderId != 0 || communityId != 0 || searchIsShowed || !XtelChatFolders.iconTabs(currentAccount)) {\n"
              "            return;\n"
              "        }\n"
              "        if (selectedDialogs != null && !selectedDialogs.isEmpty()) {\n"
              "            return;\n"
              "        }\n"
              "        final ArrayList<MessagesController.DialogFilter> filters = getMessagesController().getDialogFilters();\n"
              "        final int selected = viewPages[0].selectedType;\n"
              "        if (filters.size() > 1 && selected > 0 && selected < filters.size()) {\n"
              "            final MessagesController.DialogFilter filter = filters.get(selected);\n"
              "            if (xtelBrandTitle != null) {\n"
              "                SpannableStringBuilder folderTitle = new SpannableStringBuilder(xtelBrandTitle);\n"
              "                folderTitle.append(\"  \");\n"
              "                int folderNameStart = folderTitle.length();\n"
              "                folderTitle.append(filter.name == null ? \"\" : filter.name);\n"
              "                folderTitle.setSpan(new RelativeSizeSpan(0.5f), folderNameStart, folderTitle.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);\n"
              "                actionBar.setTitle(folderTitle, statusDrawable);\n"
              "            } else {\n"
              "                actionBar.setTitle(filter.name == null ? \"\" : filter.name);\n"
              "            }\n"
              "        } else if (xtelBrandTitle != null) {\n"
              "            actionBar.setTitle(xtelBrandTitle, statusDrawable);\n"
              "        }\n"
              "    }\n\n"
              "    private void updateFilterTabs(boolean force, boolean animated) {\n")
print("ok  B8: icon-only folder tabs with the folder name in the top bar")

replace_exact(DIALOGS,
              "                    final MessagesController.DialogFilter finalFilter = filter;\n",
              "                    final MessagesController.DialogFilter finalFilter = filter;\n"
              "                    final MessagesController.DialogFilter xtelSortFilter = dialogFilter != null ? dialogFilter : findDefaultDialogFilter();\n"
              "                    // Xtel PDF-03: current per-folder visit sort mode, including All Chats\n"
              "                    final boolean xtelSortMoreAndLastSeen = xtelSortFilter != null && XtelChatFolders.sortModeFor(currentAccount, xtelSortFilter) == XtelChatFolders.SORT_MORE_AND_LAST_SEEN;\n")
replace_exact(DIALOGS,
              "                            .addIf(hasUnread, R.drawable.msg_markread, LocaleController.getString(R.string.MarkAllAsRead), () -> {\n"
              "                                markDialogsAsRead(dialogs);\n"
              "                            })\n",
              "                            .addIf(hasUnread, R.drawable.msg_markread, LocaleController.getString(R.string.MarkAllAsRead), () -> {\n"
              "                                markDialogsAsRead(dialogs);\n"
              "                            })\n"
              "                            .addIf(xtelSortFilter != null, xtelSortMoreAndLastSeen ? R.drawable.menu_sort_date : R.drawable.msg_markunread, LocaleController.getString(xtelSortMoreAndLastSeen ? R.string.XtelSortNewest : R.string.XtelSortMoreAndLastSeen), () -> {\n"
              "                                final int xtelSort = xtelSortMoreAndLastSeen ? XtelChatFolders.SORT_NEWEST : XtelChatFolders.SORT_MORE_AND_LAST_SEEN;\n"
              "                                XtelChatFolders.rememberSortMode(currentAccount, xtelSortFilter, xtelSort);\n"
              "                                getMessagesController().sortDialogs(null);\n"
              "                                getNotificationCenter().postNotificationName(NotificationCenter.dialogsNeedReload, true);\n"
              "                                BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.filter_reorder, LocaleController.getString(xtelSort == XtelChatFolders.SORT_NEWEST ? R.string.XtelSortNewestDone : R.string.XtelSortMoreAndLastSeenDone)).show();\n"
              "                            })\n"
              "                            .addIf(dialogFilter != null && !dialogs.isEmpty(), R.drawable.msg_mute_period, LocaleController.getString(R.string.MuteForPopup), () -> {\n"
              "                                if (getParentActivity() == null) {\n"
              "                                    return;\n"
              "                                }\n"
              "                                AlertDialog.Builder builder = new AlertDialog.Builder(getParentActivity());\n"
              "                                builder.setItems(new CharSequence[]{\n"
              "                                        LocaleController.getString(R.string.XtelMute1Hour),\n"
              "                                        LocaleController.getString(R.string.XtelMute8Hours),\n"
              "                                        LocaleController.getString(R.string.XtelMute2Days)\n"
              "                                }, (dialog3, which) -> {\n"
              "                                    final int setting = which == 0 ? NotificationsController.SETTING_MUTE_HOUR : which == 1 ? NotificationsController.SETTING_MUTE_8_HOURS : NotificationsController.SETTING_MUTE_2_DAYS;\n"
              "                                    for (int i = 0; i < dialogs.size(); ++i) {\n"
              "                                        final TLRPC.Dialog muted = dialogs.get(i);\n"
              "                                        if (muted != null) {\n"
              "                                            getNotificationsController().setDialogNotificationsSettings(muted.id, 0, setting);\n"
              "                                        }\n"
              "                                    }\n"
              "                                    getNotificationCenter().postNotificationName(NotificationCenter.dialogsNeedReload);\n"
              "                                });\n"
              "                                showDialog(builder.create());\n"
              "                            })\n"
              "                            .add(R.drawable.xtel_folder_all, LocaleController.getString(XtelChatFolders.iconTabs(currentAccount) ? R.string.XtelShowFolderNames : R.string.XtelShowOnlyIcons), () -> {\n"
              "                                XtelChatFolders.setIconTabs(currentAccount, !XtelChatFolders.iconTabs(currentAccount));\n"
              "                                updateFilterTabs(true, false);\n"
              "                            })\n")
print("ok  B8: sort, mute for and icon tabs in the folder menu")

replace_exact(DIALOGS,
              "    private void reloadViewPageDialogs(ViewPage viewPage, boolean newMessage) {\n"
              "        if (viewPage.getVisibility() != View.VISIBLE) {\n"
              "            return;\n"
              "        }\n"
              "        int oldItemCount = viewPage.dialogsAdapter.getCurrentCount();\n",
              "    private void reloadViewPageDialogs(ViewPage viewPage, boolean newMessage) {\n"
              "        if (viewPage.getVisibility() != View.VISIBLE) {\n"
              "            return;\n"
              "        }\n"
              "        int oldItemCount = viewPage.dialogsAdapter.getCurrentCount();\n"
              "\n"
              "        // Xtel item 4: a list must not shift under the finger when a chat gets a message. The row at the top\n"
              "        // of the screen is remembered and put back at the same offset after the update. At the very top\n"
              "        // nothing is remembered, so a new chat still appears above as it always did.\n"
              "        final long xtelAnchorId;\n"
              "        final int xtelAnchorOffset;\n"
              "        final LinearLayoutManager xtelLayoutManager = (LinearLayoutManager) viewPage.listView.getLayoutManager();\n"
              "        if (newMessage && xtelLayoutManager != null && !pageHidesRead(viewPage)) {\n"
              "            final int xtelFirst = xtelLayoutManager.findFirstVisibleItemPosition();\n"
              "            final View xtelFirstView = xtelFirst >= 0 ? xtelLayoutManager.findViewByPosition(xtelFirst) : null;\n"
              "            if (xtelFirst > 0 && xtelFirstView != null) {\n"
              "                xtelAnchorId = viewPage.dialogsAdapter.xtelDialogIdAt(xtelFirst);\n"
              "                xtelAnchorOffset = xtelFirstView.getTop();\n"
              "            } else {\n"
              "                xtelAnchorId = 0;\n"
              "                xtelAnchorOffset = 0;\n"
              "            }\n"
              "        } else {\n"
              "            xtelAnchorId = 0;\n"
              "            xtelAnchorOffset = 0;\n"
              "        }\n")
replace_exact(DIALOGS,
              "        try {\n"
              "            viewPage.listView.setEmptyView(folderId == 0 && communityId == 0 ? viewPage.progressView : null);\n"
              "        } catch (Exception e) {\n"
              "            FileLog.e(e);\n"
              "        }\n"
              "        checkListLoad(viewPage);\n"
              "    }\n",
              "        try {\n"
              "            viewPage.listView.setEmptyView(folderId == 0 && communityId == 0 ? viewPage.progressView : null);\n"
              "        } catch (Exception e) {\n"
              "            FileLog.e(e);\n"
              "        }\n"
              "        if (xtelAnchorId != 0) {\n"
              "            // the update itself runs one frame later, so the row is put back once the list is filled again\n"
              "            AndroidUtilities.runOnUIThread(() -> {\n"
              "                final int xtelPosition = viewPage.dialogsAdapter.xtelIndexOfDialog(xtelAnchorId);\n"
              "                if (xtelPosition >= 0 && xtelLayoutManager != null) {\n"
              "                    xtelLayoutManager.scrollToPositionWithOffset(xtelPosition, xtelAnchorOffset);\n"
              "                }\n"
              "            }, 120);\n"
              "        }\n"
              "        checkListLoad(viewPage);\n"
              "    }\n")
print("ok  B8: the folder list keeps the row under the finger in place")

replace_exact("TMessagesProj/src/main/java/org/telegram/ui/Adapters/DialogsAdapter.java",
              "    @Override\n"
              "    public void notifyDataSetChanged() {\n"
              "        if (isCalculatingDiff) {\n",
              "    /**\n"
              "     * Xtel item 4: the dialog a row stands for (0 for header and hint rows), so the chats screen can\n"
              "     * remember the row at the top of the screen and put it back after a folder is re-sorted.\n"
              "     */\n"
              "    public long xtelDialogIdAt(int position) {\n"
              "        if (position < 0 || position >= itemInternals.size()) {\n"
              "            return 0;\n"
              "        }\n"
              "        return itemInternals.get(position).dialogId;\n"
              "    }\n\n"
              "    /** the row of a dialog in the list as it is now, or -1 when it is not there any more */\n"
              "    public int xtelIndexOfDialog(long dialogId) {\n"
              "        if (dialogId == 0) {\n"
              "            return -1;\n"
              "        }\n"
              "        for (int a = 0; a < itemInternals.size(); a++) {\n"
              "            if (itemInternals.get(a).dialogId == dialogId) {\n"
              "                return a;\n"
              "            }\n"
              "        }\n"
              "        return -1;\n"
              "    }\n\n"
              "    @Override\n"
              "    public void notifyDataSetChanged() {\n"
              "        if (isCalculatingDiff) {\n")
print("ok  B8: the chats adapter can name the dialog of a row")

replace_exact(STRINGS,
              '    <string name="XtelGhostMode">Ghost Mode</string>\n',
              '    <string name="XtelGhostMode">Ghost Mode</string>\n'
              '    <string name="XtelSortMoreAndLastSeen">Sort: More &amp; Last Seen</string>\n'
              '    <string name="XtelSortNewest">Sort: newest message</string>\n'
              '    <string name="XtelSortUnreadDone">Folder now sorts by unread chats first</string>\n'
              '    <string name="XtelSortMoreAndLastSeenDone">Folder now puts your latest visit first, then your most visited chats</string>\n'
              '    <string name="XtelSortNewestDone">Folder now sorts by the newest message</string>\n'
              '    <string name="XtelShowFolderNames">Show folder names</string>\n'
              '    <string name="XtelShowOnlyIcons">Show only folder icons</string>\n'
              '    <string name="XtelMute1Hour">Mute for 1 hour</string>\n'
              '    <string name="XtelMute8Hours">Mute for 8 hours</string>\n'
              '    <string name="XtelMute2Days">Mute for 2 days</string>\n')
print("ok  B8: strings for the folder menu and the icon tabs")

# 27. B9: the chat folders get a second layout (square-profile grid) and Ghost Mode - a preview of up to
# 20 messages that never marks the chat as seen. The folder title of the top bar is also refreshed
# when another tab is picked, so an icon-only strip always shows the name of the folder it opens.

shutil.copy(os.path.join(FILES, "XtelGridView.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "XtelGridView.java"))
shutil.copy(os.path.join(FILES, "XtelGhostPreview.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "XtelGhostPreview.java"))
print("ok  B9: XtelGridView.java + XtelGhostPreview.java added")
shutil.copy(os.path.join(FILES, "xtel_preview.xml"),
            path("TMessagesProj", "src", "main", "res", "drawable", "xtel_preview.xml"))
print("ok  PDF-04: separate preview icon added to the grid")

replace_exact(STRINGS,
              '    <string name="XtelMute2Days">Mute for 2 days</string>\n',
              '    <string name="XtelMute2Days">Mute for 2 days</string>\n'
              '    <string name="XtelChatsSection">Chats</string>\n'
              '    <string name="XtelLayoutGrid">Layout: grid</string>\n'
              '    <string name="XtelLayoutList">Layout: list</string>\n'
              '    <string name="XtelGhostModeInfo">Tapping the unread counter of a chat shows up to 20 messages without sending a read receipt. The chat is marked as seen only when it is opened.</string>\n'
              '    <string name="XtelGhostPreviewInfo">Not marked as seen - open the chat to mark it as read.</string>\n'
              '    <string name="XtelGhostPreviewEmpty">No messages to preview</string>\n'
              '    <string name="XtelGhostPreviewMedia">Media</string>\n'
              '    <string name="XtelGhostOpenChat">Open chat</string>\n'
              '    <string name="XtelPreviewMessages">Preview messages</string>\n'
              '    <string name="XtelAppearanceSection">Appearance</string>\n'
              '    <string name="XtelAppIconTheme">App icon theme</string>\n'
              '    <string name="XtelAppIconThemeInfo">Choose the launcher icon for Xtel.</string>\n'
              '    <string name="XtelIconTabs">Icons-only folder tabs</string>\n'
              '    <string name="XtelIconTabsInfo">When enabled, folder names are hidden and the active folder name appears next to Xtel in the top bar.</string>\n'
              '    <string name="XtelDefaultFolderLayout">Default folder layout</string>\n'
              '    <string name="XtelDefaultFolderLayoutInfo">Applies to folders that do not have an individual layout override.</string>\n'
              '    <string name="XtelDefaultFolderSort">Default folder sort</string>\n'
              '    <string name="XtelDefaultFolderSortInfo">Applies to folders that do not have an individual sort override.</string>\n'
              '    <string name="XtelDefaultSortMoreAndLastSeen">More &amp; Last Seen</string>\n'
              '    <string name="XtelDefaultSortNewest">Newest message</string>\n'
              '    <string name="XtelPrivacySection">Privacy</string>\n'
              '    <string name="XtelMessagesSection">Messages</string>\n')
print("ok  B9: strings for the grid, Ghost Mode and the preview")

# the tap area of the unread counter, so a tap there can open the preview instead of the chat
DIALOG_CELL = "TMessagesProj/src/main/java/org/telegram/ui/Cells/DialogCell.java"
replace_exact(DIALOG_CELL,
              "    private boolean drawCount;\n",
              "    private boolean drawCount;\n"
              "    /** Xtel item 5: where the unread counter was drawn, so a tap on it opens the Ghost Mode preview */\n"
              "    public final RectF xtelUnreadBadgeRect = new RectF();\n")
replace_exact(DIALOG_CELL,
              "                rect.set(x, countTop, x + countWidth + dp(BADGE_TEXT_PADDING * 2), countTop + dp(BADGE_SIZE));\n",
              "                rect.set(x, countTop, x + countWidth + dp(BADGE_TEXT_PADDING * 2), countTop + dp(BADGE_SIZE));\n"
              "                xtelUnreadBadgeRect.set(rect);\n")
replace_exact(DIALOG_CELL,
              "    public boolean isUnread() {\n",
              "    /** Xtel item 5: true when the touch of the row landed on the unread counter */\n"
              "    public boolean xtelHitUnreadBadge(float x, float y) {\n"
              "        return (drawCount || drawMention) && !xtelUnreadBadgeRect.isEmpty() && xtelUnreadBadgeRect.contains(x, y);\n"
              "    }\n\n"
              "    public boolean isUnread() {\n")
print("ok  B9: the chat row remembers where its unread counter is")

replace_exact(DIALOGS,
              "        private int selectedType;\n",
              "        private int selectedType;\n"
              "        /** Xtel item 5: the square-profile grid of this folder, built the first time it is picked */\n"
              "        private XtelGridView xtelGridView;\n")
replace_exact(DIALOGS,
              "            viewPage.listView.setOnItemClickListener((view, position, x, y) -> {\n"
              "                if (view instanceof GraySectionCell)\n",
              "            viewPage.listView.setOnItemClickListener((view, position, x, y) -> {\n"
              "                if (view instanceof DialogCell && XtelChatFolders.ghostMode(currentAccount) && ((DialogCell) view).xtelHitUnreadBadge(x, y)) {\n"
              "                    XtelGhostPreview.show(DialogsActivity.this, ((DialogCell) view).getDialogId());\n"
              "                    return;\n"
              "                }\n"
              "                if (view instanceof GraySectionCell)\n")
replace_exact(DIALOGS,
              "                        updateCounters(false);\n"
              "                        updateUnreadOnlyBanner(true);\n",
              "                        updateCounters(false);\n"
              "                        updateUnreadOnlyBanner(true);\n"
              "                        // Xtel items 4 and 5: the strip and the grid belong to the page that was just opened\n"
              "                        updateXtelFolderTitle();\n"
              "                        applyXtelLayoutMode();\n")
replace_exact(DIALOGS,
              "                filterTabsView.finishAddingTabs(animatedUpdateItems);\n"
              "                updateXtelFolderTitle();\n",
              "                filterTabsView.finishAddingTabs(animatedUpdateItems);\n"
              "                updateXtelFolderTitle();\n"
              "                applyXtelLayoutMode();\n")
replace_exact(DIALOGS,
              "        viewPages[a].dialogsAdapter.setDialogsType(viewPages[a].dialogsType);\n"
              "        updateXtelFolderTitle();\n",
              "        viewPages[a].dialogsAdapter.setDialogsType(viewPages[a].dialogsType);\n"
              "        updateXtelFolderTitle();\n"
              "        applyXtelLayoutMode();\n")
replace_exact(DIALOGS,
              "    private void updateXtelFolderTitle() {\n",
              "    /**\n"
              "     * Xtel item 5: shows the square-profile grid of the open folder, or the Telegram list when the\n"
              "     * folder is on the list layout. The grid reads the rows of the list, so the order, the filters\n"
              "     * and the pinning stay in one place and the two layouts can never disagree. The list is hidden\n"
              "     * rather than removed, so pulling to refresh and the archive gesture keep working.\n"
              "     */\n"
              "    private void applyXtelLayoutMode() {\n"
              "        if (viewPages == null || initialDialogsType != DIALOGS_TYPE_DEFAULT || folderId != 0 || communityId != 0) {\n"
              "            return;\n"
              "        }\n"
              "        for (int a = 0; a < viewPages.length; a++) {\n"
              "            final ViewPage page = viewPages[a];\n"
              "            if (page == null || page.dialogsAdapter == null) {\n"
              "                continue;\n"
              "            }\n"
              "            final boolean grid = page.selectedType >= 0\n"
              "                    && XtelChatFolders.layoutMode(currentAccount, page.selectedType) == XtelChatFolders.LAYOUT_GRID;\n"
              "            if (grid) {\n"
              "                if (page.xtelGridView == null) {\n"
              "                    page.xtelGridView = new XtelGridView(getContext(), currentAccount, getResourceProvider(), new XtelGridView.Source() {\n"
              "                        @Override\n"
              "                        public int xtelDialogRowCount() {\n"
              "                            return page.dialogsAdapter == null ? 0 : page.dialogsAdapter.getItemCount();\n"
              "                        }\n\n"
              "                        @Override\n"
              "                        public int xtelTopInset() {\n"
              "                            return page.listView == null ? 0 : page.listView.getPaddingTop();\n"
              "                        }\n\n"
              "                        @Override\n"
              "                        public boolean xtelIsDialogRow(int row) {\n"
              "                            try {\n"
              "                                return page.dialogsAdapter != null && page.dialogsAdapter.getItemViewType(row) == DialogsAdapter.VIEW_TYPE_DIALOG;\n"
              "                            } catch (Exception e) {\n"
              "                                return false;\n"
              "                            }\n"
              "                        }\n\n"
              "                        @Override\n"
              "                        public TLRPC.Dialog xtelDialogAt(int row) {\n"
              "                            Object item = page.dialogsAdapter == null ? null : page.dialogsAdapter.getItem(row);\n"
              "                            return item instanceof TLRPC.Dialog ? (TLRPC.Dialog) item : null;\n"
              "                        }\n\n"
              "                        @Override\n"
              "                        public void xtelOpenDialog(long dialogId) {\n"
              "                            openXtelDialog(dialogId);\n"
              "                        }\n\n"
              "                        @Override\n"
              "                        public void xtelPreviewDialog(long dialogId) {\n"
              "                            XtelGhostPreview.show(DialogsActivity.this, dialogId);\n"
              "                        }\n"
              "                    });\n"
              "                    page.addView(page.xtelGridView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));\n"
              "                }\n"
              "                page.xtelGridView.refresh();\n"
              "                page.xtelGridView.setVisibility(View.VISIBLE);\n"
              "                page.listView.setVisibility(View.INVISIBLE);\n"
              "            } else {\n"
              "                if (page.xtelGridView != null) {\n"
              "                    page.xtelGridView.setVisibility(View.GONE);\n"
              "                }\n"
              "                page.listView.setVisibility(View.VISIBLE);\n"
              "            }\n"
              "        }\n"
              "    }\n\n"
              "    /** opens a chat from the grid through Telegram's own chat screen, so Seen works as usual */\n"
              "    private void openXtelDialog(long dialogId) {\n"
              "        Bundle args = new Bundle();\n"
              "        args.putLong(\"dialog_id\", dialogId);\n"
              "        presentFragment(new ChatActivity(args));\n"
              "    }\n\n"
              "    private void updateXtelFolderTitle() {\n")
replace_exact(DIALOGS,
              "                            .add(R.drawable.xtel_folder_all, LocaleController.getString(XtelChatFolders.iconTabs(currentAccount) ? R.string.XtelShowFolderNames : R.string.XtelShowOnlyIcons), () -> {\n"
              "                                XtelChatFolders.setIconTabs(currentAccount, !XtelChatFolders.iconTabs(currentAccount));\n"
              "                                updateFilterTabs(true, false);\n"
              "                            })\n",
              "                            .add(R.drawable.xtel_folder_all, LocaleController.getString(XtelChatFolders.iconTabs(currentAccount) ? R.string.XtelShowFolderNames : R.string.XtelShowOnlyIcons), () -> {\n"
              "                                XtelChatFolders.setIconTabs(currentAccount, !XtelChatFolders.iconTabs(currentAccount));\n"
              "                                updateFilterTabs(true, false);\n"
              "                            })\n"
              "                            .add(R.drawable.xtel_folder_all, LocaleController.getString(viewPages[0].selectedType >= 0 && XtelChatFolders.layoutMode(currentAccount, viewPages[0].selectedType) == XtelChatFolders.LAYOUT_GRID ? R.string.XtelLayoutList : R.string.XtelLayoutGrid), () -> {\n"
              "                                final int xtelLayout = viewPages[0].selectedType >= 0 && XtelChatFolders.layoutMode(currentAccount, viewPages[0].selectedType) == XtelChatFolders.LAYOUT_GRID ? XtelChatFolders.LAYOUT_LIST : XtelChatFolders.LAYOUT_GRID;\n"
              "                                XtelChatFolders.setLayoutMode(currentAccount, viewPages[0].selectedType, xtelLayout);\n"
              "                                applyXtelLayoutMode();\n"
              "                            })\n")
print("ok  B9: the folder menu switches the layout and the grid follows the open folder")

# the 3-dot menu of the chats screen keeps Night Mode and Saved Messages; Contacts, Calls and New
# Group are reached from the side menu and the compose button, so they no longer repeat here
replace_exact(DIALOGS,
              "        io.addGap();\n"
              "        io.add(R.drawable.msg_contacts, getString(R.string.Contacts), () -> {\n"
              "            presentFragment(new ContactsActivity(null));\n"
              "        });\n"
              "        io.add(R.drawable.msg_calls, getString(R.string.Calls), () -> {\n"
              "            presentFragment(new CallLogActivity());\n"
              "        });\n"
              "        io.addGap();\n"
              "        io.add(R.drawable.outline_groups_24, getString(R.string.NewGroup), () -> {\n"
              "            Bundle args = new Bundle();\n"
              "            presentFragment(new GroupCreateActivity(args));\n"
              "        });\n"
              "        io.add(R.drawable.outline_saved_24, getString(R.string.SavedMessages), () -> {\n",
              "        io.addGap();\n"
              "        io.add(R.drawable.outline_saved_24, getString(R.string.SavedMessages), () -> {\n")
print("ok  B9: the 3-dot menu no longer repeats Contacts, Calls and New Group")

print("ok  B3: XtelSettingsActivity + Settings row + side menu")

print("ok  B3: XtelSettingsActivity + Settings row + side menu")
# 19. Xtel item 6: Plus Messenger's "Message details" in the message menu. Telegram only has
# OPTION_VIEW_STATISTICS, which loads the admin-only statistics sheet, so a normal reader can never
# see the views/forwards/comments of a channel post. The item is added in fillMessageMenu (any channel
# message that already has a counter), handled in processSelectedOption, and drawn by a small helper that
# reads only the counters the list downloaded - no extra request, no new permission.
replace_exact("TMessagesProj/src/main/res/values/strings.xml",
              '    <string name="Views_other">%1$s views</string>\n',
              '    <string name="Views_other">%1$s views</string>\n'
              '    <string name="XtelMessageDetails">Message details</string>\n'
              '    <string name="XtelMessageDetailsViews">Views: %1$s</string>\n'
              '    <string name="XtelMessageDetailsForwards">Forwards: %1$s</string>\n'
              '    <string name="XtelMessageDetailsComments">Comments: %1$s</string>\n'
              '    <string name="XtelMessageDetailsEmpty">No views or forwards yet.</string>\n')
replace_exact(CHAT,
              "    public final static int OPTION_GIFT_ONCHAIN_OFFER_DECLINE = 119;\n",
              "    public final static int OPTION_GIFT_ONCHAIN_OFFER_DECLINE = 119;\n"
              "    /** Xtel item 6: Plus Messenger's message details (Telegram only has the admin-only\n"
              "     *  statistics sheet, OPTION_VIEW_STATISTICS) */\n"
              "    public final static int OPTION_XTEL_MESSAGE_DETAILS = 120;\n")
replace_exact(CHAT,
              "        final @DrawableRes int deleteIconRes;\n",
              "        // Xtel item 6: Plus Messenger's \"Message details\": views, forwards and comments of a channel\n"
              "        // post, readable without admin rights. The counters come from the message the list already has,\n"
              "        // so opening it sends no request.\n"
              "        if (!isEphemeral && chatMode == MODE_DEFAULT && currentChat != null && ChatObject.isChannel(currentChat) &&\n"
              "                selectedObject != null && !selectedObject.isSponsored() && !selectedObject.isSending() && selectedObject.getId() > 0 &&\n"
              "                (message.messageOwner.views != 0 || message.messageOwner.forwards != 0 || selectedObject.getRepliesCount() > 0)) {\n"
              "            items.add(LocaleController.getString(R.string.XtelMessageDetails));\n"
              "            options.add(OPTION_XTEL_MESSAGE_DETAILS);\n"
              "            icons.add(R.drawable.msg_info);\n"
              "        }\n\n"
              "        final @DrawableRes int deleteIconRes;\n")
replace_exact(CHAT,
              "            case OPTION_REPORT_CHAT: {\n",
              "            case OPTION_XTEL_MESSAGE_DETAILS: {\n"
              "                if (selectedObject != null && selectedObject.messageOwner != null) {\n"
              "                    showXtelMessageDetails(selectedObject);\n"
              "                }\n"
              "                break;\n"
              "            }\n"
              "            case OPTION_REPORT_CHAT: {\n")
replace_exact(CHAT,
              "    public void fillMessageMenu(\n",
              "    /** Xtel item 6: Plus Messenger's \"Message details\": the counters of a channel post, taken\n"
              "     *  from the message already in the list. Telegram's own view statistics need admin rights, so\n"
              "     *  a reader could never see them.\n"
              "     */\n"
              "    private void showXtelMessageDetails(MessageObject messageObject) {\n"
              "        if (getParentActivity() == null) {\n"
              "            return;\n"
              "        }\n"
              "        final int views = Math.max(0, messageObject.messageOwner.views);\n"
              "        final int forwards = Math.max(0, messageObject.messageOwner.forwards);\n"
              "        final int comments = Math.max(0, messageObject.getRepliesCount());\n"
              "        final String details;\n"
              "        if (views == 0 && forwards == 0 && comments == 0) {\n"
              "            details = LocaleController.getString(R.string.XtelMessageDetailsEmpty);\n"
              "        } else {\n"
              "            final StringBuilder builder = new StringBuilder();\n"
              "            builder.append(LocaleController.formatString(R.string.XtelMessageDetailsViews, Integer.toString(views)));\n"
              "            if (forwards != 0) {\n"
              "                builder.append('\\n').append(LocaleController.formatString(R.string.XtelMessageDetailsForwards, Integer.toString(forwards)));\n"
              "            }\n"
              "            if (comments != 0) {\n"
              "                builder.append('\\n').append(LocaleController.formatString(R.string.XtelMessageDetailsComments, Integer.toString(comments)));\n"
              "            }\n"
              "            details = builder.toString();\n"
              "        }\n"
              "        final AlertDialog.Builder builder = new AlertDialog.Builder(getParentActivity(), themeDelegate);\n"
              "        builder.setTitle(LocaleController.getString(R.string.XtelMessageDetails));\n"
              "        builder.setMessage(details);\n"
              "        builder.setPositiveButton(LocaleController.getString(R.string.OK), null);\n"
              "        showDialog(builder.create());\n"
              "    }\n\n"
              "    public void fillMessageMenu(\n")
print("ok  B10: Plus Messenger's Message details in the message menu")

print("ok  B4: Select All action")
print("ok  B7: default icon alias made explicit")
print("ok  B5: full-width messages with an Xtel Settings switch")
print("ok  B8: ready-made chat folders")

# 29. B12: three Xtel launcher icon themes (gold, bronze, purple), using the generated Xtel foreground.
ICON_CONTROLLER = "TMessagesProj/src/main/java/org/telegram/ui/LauncherIconController.java"
replace_exact(ICON_CONTROLLER,
              '        AQUA("AquaIcon", R.drawable.icon_4_background_sa, R.mipmap.icon_foreground_sa, R.string.AppIconAqua),\n',
              '        AQUA("AquaIcon", R.drawable.icon_4_background_sa, R.mipmap.icon_foreground, R.string.AppIconAqua),\n'
              '        GOLD("GoldIcon", R.drawable.xtel_gold_icon_bg, R.mipmap.icon_foreground, R.string.AppIconGold),\n'
              '        BRONZE("BronzeIcon", R.drawable.xtel_bronze_icon_bg, R.mipmap.icon_foreground, R.string.AppIconBronze),\n'
              '        PURPLE("PurpleIcon", R.drawable.xtel_purple_icon_bg, R.mipmap.icon_foreground, R.string.AppIconPurple),\n')
replace_exact(STRINGS,
              '    <string name="AppIconAqua">Aqua</string>\n',
              '    <string name="AppIconAqua">Aqua</string>\n'
              '    <string name="AppIconGold">Gold</string>\n'
              '    <string name="AppIconBronze">Bronze</string>\n'
              '    <string name="AppIconPurple">Purple</string>\n')
NOX_ALIAS = '''        <activity-alias
            android:enabled="false"
            android:name="org.telegram.messenger.NoxIcon"
            android:targetActivity="org.telegram.ui.LaunchActivity"
            android:icon="@mipmap/icon_2_launcher"
            android:roundIcon="@mipmap/icon_2_launcher_round"
            android:exported="true">

            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
                <category android:name="android.intent.category.MULTIWINDOW_LAUNCHER" />
            </intent-filter>
            <meta-data android:name="android.app.shortcuts" android:resource="@xml/shortcuts" />
        </activity-alias>
'''
NEW_ALIASES = NOX_ALIAS + '''
        <activity-alias
            android:enabled="false"
            android:name="org.telegram.messenger.GoldIcon"
            android:targetActivity="org.telegram.ui.LaunchActivity"
            android:icon="@mipmap/xtel_gold_launcher"
            android:roundIcon="@mipmap/xtel_gold_launcher_round"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
                <category android:name="android.intent.category.MULTIWINDOW_LAUNCHER" />
            </intent-filter>
            <meta-data android:name="android.app.shortcuts" android:resource="@xml/shortcuts" />
        </activity-alias>

        <activity-alias
            android:enabled="false"
            android:name="org.telegram.messenger.BronzeIcon"
            android:targetActivity="org.telegram.ui.LaunchActivity"
            android:icon="@mipmap/xtel_bronze_launcher"
            android:roundIcon="@mipmap/xtel_bronze_launcher_round"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
                <category android:name="android.intent.category.MULTIWINDOW_LAUNCHER" />
            </intent-filter>
            <meta-data android:name="android.app.shortcuts" android:resource="@xml/shortcuts" />
        </activity-alias>

        <activity-alias
            android:enabled="false"
            android:name="org.telegram.messenger.PurpleIcon"
            android:targetActivity="org.telegram.ui.LaunchActivity"
            android:icon="@mipmap/xtel_purple_launcher"
            android:roundIcon="@mipmap/xtel_purple_launcher_round"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
                <category android:name="android.intent.category.MULTIWINDOW_LAUNCHER" />
            </intent-filter>
            <meta-data android:name="android.app.shortcuts" android:resource="@xml/shortcuts" />
        </activity-alias>
'''
replace_exact(MANIFEST,
              NOX_ALIAS + '\n        <activity\n            android:name="org.telegram.ui.LaunchActivity"',
              NEW_ALIASES + '\n        <activity\n            android:name="org.telegram.ui.LaunchActivity"')
ICON_RES = path("TMessagesProj", "src", "main", "res")
os.makedirs(os.path.join(ICON_RES, "drawable"), exist_ok=True)
os.makedirs(os.path.join(ICON_RES, "mipmap"), exist_ok=True)
os.makedirs(os.path.join(ICON_RES, "mipmap-anydpi-v26"), exist_ok=True)
icon_themes = {
    "gold": ("#F7D77A", "#A96C12"),
    "bronze": ("#E0A477", "#70402B"),
    "purple": ("#C39BFF", "#54269A"),
}
for theme, (start, end) in icon_themes.items():
    bg = f'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <gradient android:type="linear" android:angle="270"
        android:startColor="{start}" android:endColor="{end}" />
</shape>
'''
    write(os.path.join(ICON_RES, "drawable", f"xtel_{theme}_icon_bg.xml"), bg)
    # Pre-Android 8 fallback: same Xtel foreground over the theme gradient.
    fallback = f'''<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:drawable="@drawable/xtel_{theme}_icon_bg" />
    <item><bitmap android:src="@mipmap/icon_foreground" android:gravity="center" /></item>
</layer-list>
'''
    adaptive = f'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/xtel_{theme}_icon_bg" />
    <foreground android:drawable="@mipmap/icon_foreground" />
    <monochrome android:drawable="@drawable/icon_plane" />
</adaptive-icon>
'''
    for suffix in ("", "_round"):
        write(os.path.join(ICON_RES, "mipmap", f"xtel_{theme}_launcher{suffix}.xml"), fallback)
        write(os.path.join(ICON_RES, "mipmap-anydpi-v26", f"xtel_{theme}_launcher{suffix}.xml"), adaptive)
print("ok  B12: Gold, Bronze and Purple launcher icons use the generated Xtel foreground")


# 30. B13: tapping the avatar in the chat list opens Share / Copy / Direct Share.
DIALOG_CELL = "TMessagesProj/src/main/java/org/telegram/ui/Cells/DialogCell.java"
replace_exact(DIALOG_CELL,
              "    private long currentDialogId;\n",
              "    private long currentDialogId;\n    private boolean xtelAvatarPressed;\n")
replace_exact(DIALOG_CELL,
              "    public boolean onInterceptTouchEvent(MotionEvent ev) {\n"
              "        if (rightFragmentOpenedProgress == 0 && !isTopic && !isShareToStoryCell && storyParams.checkOnTouchEvent(ev, this)) {\n",
              "    public boolean onInterceptTouchEvent(MotionEvent ev) {\n"
              "        if (ev.getAction() == MotionEvent.ACTION_DOWN && rightFragmentOpenedProgress == 0 && !isTopic && !isShareToStoryCell && delegate != null && delegate.canClickButtonInside() && avatarImage.isInsideImage(ev.getX(), ev.getY())) {\n"
              "            xtelAvatarPressed = true;\n"
              "            return true;\n"
              "        }\n"
              "        if (xtelAvatarPressed) {\n"
              "            return true;\n"
              "        }\n"
              "        if (rightFragmentOpenedProgress == 0 && !isTopic && !isShareToStoryCell && storyParams.checkOnTouchEvent(ev, this)) {\n")
replace_exact(DIALOG_CELL,
              "    public boolean dispatchTouchEvent(MotionEvent ev) {\n"
              "        if (!isTopic && !isShareToStoryCell && ev.getAction() == MotionEvent.ACTION_UP || ev.getAction() == MotionEvent.ACTION_CANCEL) {\n",
              "    public boolean dispatchTouchEvent(MotionEvent ev) {\n"
              "        if (!xtelAvatarPressed && !isTopic && !isShareToStoryCell && (ev.getAction() == MotionEvent.ACTION_UP || ev.getAction() == MotionEvent.ACTION_CANCEL)) {\n")
replace_exact(DIALOG_CELL,
              "    public boolean onTouchEvent(MotionEvent event) {\n"
              "        if (rightFragmentOpenedProgress == 0 && !isTopic && !isShareToStoryCell && storyParams.checkOnTouchEvent(event, this)) {\n",
              "    public boolean onTouchEvent(MotionEvent event) {\n"
              "        if (xtelAvatarPressed) {\n"
              "            if (event.getAction() == MotionEvent.ACTION_UP) {\n"
              "                boolean hitAvatar = avatarImage.isInsideImage(event.getX(), event.getY());\n"
              "                xtelAvatarPressed = false;\n"
              "                if (hitAvatar && delegate != null) {\n"
              "                    delegate.onAvatarClicked(this);\n"
              "                }\n"
              "                return true;\n"
              "            } else if (event.getAction() == MotionEvent.ACTION_CANCEL) {\n"
              "                xtelAvatarPressed = false;\n"
              "                return true;\n"
              "            }\n"
              "            return true;\n"
              "        }\n"
              "        if (rightFragmentOpenedProgress == 0 && !isTopic && !isShareToStoryCell && storyParams.checkOnTouchEvent(event, this)) {\n")
replace_exact(DIALOG_CELL,
              "        void onButtonClicked(DialogCell dialogCell);\n"
              "        void onButtonLongPress(DialogCell dialogCell);\n",
              "        void onButtonClicked(DialogCell dialogCell);\n"
              "        void onButtonLongPress(DialogCell dialogCell);\n"
              "        default void onAvatarClicked(DialogCell dialogCell) { }\n")
ADAPTER = "TMessagesProj/src/main/java/org/telegram/ui/Adapters/DialogsAdapter.java"
replace_exact(ADAPTER,
              "    @Override\n"
              "    public void onButtonClicked(DialogCell dialogCell) {\n\n"
              "    }\n",
              "    @Override\n"
              "    public void onButtonClicked(DialogCell dialogCell) {\n\n"
              "    }\n\n"
              "    @Override\n"
              "    public void onAvatarClicked(DialogCell dialogCell) {\n"
              "        if (parentFragment != null) {\n"
              "            parentFragment.showXtelAvatarMenu(dialogCell);\n"
              "        }\n"
              "    }\n")
replace_exact(STRINGS,
              '    <string name="XtelGhostMode">Ghost Mode</string>\n',
              '    <string name="XtelGhostMode">Ghost Mode</string>\n'
              '    <string name="XtelAvatarShare">Share</string>\n'
              '    <string name="XtelAvatarCopy">Copy</string>\n'
              '    <string name="XtelAvatarDirectShare">Direct Share</string>\n')
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
              "    public void showSelectStatusDialog() {\n",
              "    public void showXtelAvatarMenu(DialogCell cell) {\n"
              "        if (cell == null || getParentActivity() == null) {\n"
              "            return;\n"
              "        }\n"
              "        final long dialogId = cell.getDialogId();\n"
              "        final TLRPC.User user = DialogObject.isUserDialog(dialogId) ? getMessagesController().getUser(dialogId) : null;\n"
              "        final TLRPC.Chat chat = user == null ? getMessagesController().getChat(-dialogId) : null;\n"
              "        String titleValue = user != null ? UserObject.getUserName(user) : chat != null ? chat.title : null;\n"
              "        final String title = TextUtils.isEmpty(titleValue) ? getString(R.string.AppName) : titleValue;\n"
              "        String link = null;\n"
              "        String username = user != null ? UserObject.getPublicUsername(user) : chat != null ? ChatObject.getPublicUsername(chat) : null;\n"
              "        if (!TextUtils.isEmpty(username)) {\n"
              "            link = \"https://t.me/\" + username;\n"
              "        } else if (user != null && !TextUtils.isEmpty(user.phone)) {\n"
              "            link = \"+\" + user.phone;\n"
              "        } else if (user != null) {\n"
              "            link = \"tg://openmessage?user_id=\" + user.id;\n"
              "        } else if (chat != null) {\n"
              "            link = \"tg://openmessage?chat_id=\" + chat.id;\n"
              "        }\n"
              "        final String shareText = TextUtils.isEmpty(link) || title.equals(link) ? title : title + \"\\n\" + link;\n"
              "        final String copyText = TextUtils.isEmpty(link) ? title : link;\n"
              "        AlertDialog.Builder builder = new AlertDialog.Builder(getParentActivity());\n"
              "        builder.setItems(new CharSequence[] {\n"
              "                getString(R.string.XtelAvatarShare),\n"
              "                getString(R.string.XtelAvatarCopy),\n"
              "                getString(R.string.XtelAvatarDirectShare)\n"
              "        }, (dialog, which) -> {\n"
              "            if (which == 1) {\n"
              "                AndroidUtilities.addToClipboard(copyText);\n"
              "                Toast.makeText(getParentActivity(), R.string.LinkCopied, Toast.LENGTH_SHORT).show();\n"
              "            } else if (which == 0 || which == 2) {\n"
              "                Intent sendIntent = new Intent(Intent.ACTION_SEND);\n"
              "                sendIntent.setType(\"text/plain\");\n"
              "                sendIntent.putExtra(Intent.EXTRA_TEXT, shareText);\n"
              "                sendIntent.putExtra(Intent.EXTRA_TITLE, title);\n"
              "                sendIntent.setClipData(android.content.ClipData.newPlainText(title, shareText));\n"
              "                try {\n"
              "                    if (which == 0) {\n"
              "                        getParentActivity().startActivity(Intent.createChooser(sendIntent, getString(R.string.XtelAvatarShare)));\n"
              "                    } else {\n"
              "                        try {\n"
              "                            getParentActivity().startActivity(sendIntent);\n"
              "                        } catch (Exception noDirectTarget) {\n"
              "                            getParentActivity().startActivity(Intent.createChooser(sendIntent, getString(R.string.XtelAvatarDirectShare)));\n"
              "                        }\n"
              "                    }\n"
              "                } catch (Exception e) {\n"
              "                    FileLog.e(e);\n"
              "                }\n"
              "            }\n"
              "        });\n"
              "        showDialog(builder.create());\n"
              "    }\n\n"
              "    public void showSelectStatusDialog() {\n")
print("ok  B13: avatar Share / Copy / Direct Share menu")




# 31. B6: cancel network streaming at the user's request, but let ExoPlayer
# consume only the contiguous bytes that were already downloaded at that instant.
STREAM = "TMessagesProj/src/main/java/org/telegram/messenger/FileStreamLoadOperation.java"
replace_exact(STREAM,
              "    private FileLoadOperation loadOperation;\n",
              "    private volatile FileLoadOperation loadOperation;\n")
replace_exact(STREAM,
              "    private boolean opened;\n    private long currentOffset;\n",
              "    private volatile boolean opened;\n    private volatile long currentOffset;\n")
replace_exact(STREAM,
              "    private CountDownLatch countDownLatch;\n",
              "    private volatile CountDownLatch countDownLatch;\n")
replace_exact(STREAM,
              "    private volatile boolean opened;\n",
              "    private volatile boolean opened;\n"
              "    private final Object cancelLock = new Object();\n"
              "    private volatile boolean downloadCancelled;\n"
              "    private volatile long cancelledEndOffset = -1;\n")
replace_exact(STREAM,
              "        allStreams.put(document.id, this);\n"
              "        currentOffset = dataSpec.position;\n"
              "        requestedLength = dataSpec.length;\n"
              "        loadOperation = FileLoader.getInstance(currentAccount).loadStreamFile(this, document, null, parentObject, currentOffset, false, getCurrentPriority());\n"
              "        bytesTransferred = 0;\n"
              "        bytesRemaining = document.size - dataSpec.position;\n"
              "        if (requestedLength != C.LENGTH_UNSET) {\n"
              "            bytesRemaining = Math.min(bytesRemaining, requestedLength - bytesTransferred);\n"
              "        }\n"
              "        opened = true;\n",
              "        currentOffset = dataSpec.position;\n"
              "        requestedLength = dataSpec.length;\n"
              "        downloadCancelled = false;\n"
              "        cancelledEndOffset = -1;\n"
              "        bytesTransferred = 0;\n"
              "        bytesRemaining = document.size - dataSpec.position;\n"
              "        if (requestedLength != C.LENGTH_UNSET) {\n"
              "            bytesRemaining = Math.min(bytesRemaining, requestedLength - bytesTransferred);\n"
              "        }\n"
              "        opened = true;\n"
              "        synchronized (cancelLock) {\n"
              "            allStreams.put(document.id, this);\n"
              "            loadOperation = FileLoader.getInstance(currentAccount).loadStreamFile(this, document, null, parentObject, currentOffset, false, getCurrentPriority());\n"
              "        }\n")
replace_exact(STREAM,
              "        allStreams.remove(document.id);\n",
              "        allStreams.remove(document.id, this);\n")
replace_exact(STREAM,
              "    @Override\n"
              "    public int read(byte[] buffer, int offset, int readLength) throws IOException {\n",
              "    /** Stops further network requests while preserving the already downloaded contiguous buffer. */\n"
              "    public static void cancelStreamDownload(int account, long documentId) {\n"
              "        FileStreamLoadOperation stream = allStreams.get(documentId);\n"
              "        if (stream != null && stream.currentAccount == account) {\n"
              "            stream.cancelDownload();\n"
              "        }\n"
              "    }\n\n"
              "    private void cancelDownload() {\n"
              "        synchronized (cancelLock) {\n"
              "            if (downloadCancelled) {\n"
              "                return;\n"
              "            }\n"
              "            long offset = currentOffset;\n"
              "            long bufferedLength = 0;\n"
              "            FileLoadOperation operation = loadOperation;\n"
              "            if (operation != null && document != null) {\n"
              "                try {\n"
              "                    bufferedLength = operation.getDownloadedLengthFromOffset(offset, Math.max(0L, document.size - offset))[0];\n"
              "                } catch (Throwable e) {\n"
              "                    FileLog.e(e);\n"
              "                }\n"
              "            } else if (currentFile != null) {\n"
              "                bufferedLength = Math.max(0L, currentFile.length() - offset);\n"
              "            }\n"
              "            cancelledEndOffset = offset + bufferedLength;\n"
              "            downloadCancelled = true;\n"
              "            CountDownLatch latch = countDownLatch;\n"
              "            countDownLatch = null;\n"
              "            if (latch != null) {\n"
              "                latch.countDown();\n"
              "            }\n"
              "        }\n"
              "    }\n\n"
              "    @Override\n"
              "    public int read(byte[] buffer, int offset, int readLength) throws IOException {\n")
replace_exact(STREAM,
              "                while ((availableLength == 0 && opened) || file == null) {\n"
              "                    availableLength = (int) loadOperation.getDownloadedLengthFromOffset(currentOffset, readLength)[0];\n",
              "                while (opened && (availableLength == 0 || file == null)) {\n"
              "                    if (downloadCancelled) {\n"
              "                        long bufferedRemaining = cancelledEndOffset - currentOffset;\n"
              "                        if (bufferedRemaining <= 0) {\n"
              "                            return C.RESULT_END_OF_INPUT;\n"
              "                        }\n"
              "                        if (file == null) {\n"
              "                            File candidate = currentFile;\n"
              "                            if (candidate == null && loadOperation != null) {\n"
              "                                candidate = loadOperation.getCurrentFileFast();\n"
              "                            }\n"
              "                            if (candidate != null) {\n"
              "                                try {\n"
              "                                    currentFile = candidate;\n"
              "                                    file = new RandomAccessFile(candidate, \"r\");\n"
              "                                    file.seek(currentOffset);\n"
              "                                } catch (Exception e) {\n"
              "                                    FileLog.e(e);\n"
              "                                    file = null;\n"
              "                                }\n"
              "                            }\n"
              "                        }\n"
              "                        if (file == null) {\n"
              "                            return C.RESULT_END_OF_INPUT;\n"
              "                        }\n"
              "                        availableLength = (int) Math.min((long) readLength, bufferedRemaining);\n"
              "                        break;\n"
              "                    }\n"
              "                    availableLength = (int) loadOperation.getDownloadedLengthFromOffset(currentOffset, readLength)[0];\n")
replace_exact(STREAM,
              "                    if (availableLength == 0) {\n"
              "                        countDownLatch = new CountDownLatch(1);\n"
              "                        FileLoadOperation loadOperation = FileLoader.getInstance(currentAccount).loadStreamFile(this, document, null, parentObject, currentOffset, false, getCurrentPriority());\n"
              "                        if (this.loadOperation != loadOperation) {\n"
              "//                            FileLog.e(\"FileStreamLoadOperation \" + document.id + \" read: changed operation!\");\n"
              "                            this.loadOperation.removeStreamListener(this);\n"
              "                            this.loadOperation = loadOperation;\n"
              "                        }\n"
              "//                        FileLog.e(\"FileStreamLoadOperation \" + document.id + \" read sleeping.... Zzz\");\n"
              "                        if (countDownLatch != null) {\n"
              "                            countDownLatch.await();\n"
              "                            countDownLatch = null;\n"
              "                        }\n"
              "                    }\n",
              "                    if (availableLength == 0) {\n"
              "                        CountDownLatch latch;\n"
              "                        synchronized (cancelLock) {\n"
              "                            if (downloadCancelled) {\n"
              "                                latch = null;\n"
              "                            } else {\n"
              "                                countDownLatch = new CountDownLatch(1);\n"
              "                                latch = countDownLatch;\n"
              "                                FileLoadOperation nextOperation = FileLoader.getInstance(currentAccount).loadStreamFile(this, document, null, parentObject, currentOffset, false, getCurrentPriority());\n"
              "                                if (this.loadOperation != nextOperation) {\n"
              "//                                    FileLog.e(\"FileStreamLoadOperation \" + document.id + \" read: changed operation!\");\n"
              "                                    this.loadOperation.removeStreamListener(this);\n"
              "                                    this.loadOperation = nextOperation;\n"
              "                                }\n"
              "                            }\n"
              "                        }\n"
              "                        if (downloadCancelled) {\n"
              "                            continue;\n"
              "                        }\n"
              "                        if (latch != null) {\n"
              "                            latch.await();\n"
              "                            if (countDownLatch == latch) {\n"
              "                                countDownLatch = null;\n"
              "                            }\n"
              "                        }\n"
              "                        if (downloadCancelled) {\n"
              "                            continue;\n"
              "                        }\n"
              "                    }\n")
replace_exact(STREAM,
              "                            } catch (Throwable e) {\n"
              "                                if (loadOperation.isFinished() && !currentFile.exists()) {\n"
              "                                    FileLoader.getInstance(currentAccount).cancelLoadFile(loadOperation.getFileName());\n"
              "                                    FileLoadOperation newLoadOperation = FileLoader.getInstance(currentAccount).loadStreamFile(this, document, null, parentObject, currentOffset, false, getCurrentPriority());\n"
              "                                    if (this.loadOperation != newLoadOperation) {\n"
              "//                            FileLog.e(\"FileStreamLoadOperation \" + document.id + \" read: changed operation!\");\n"
              "                                        this.loadOperation.removeStreamListener(this);\n"
              "                                        this.loadOperation = newLoadOperation;\n"
              "                                    }\n"
              "                                }\n"
              "                            }\n",
              "                            } catch (Throwable e) {\n"
              "                                synchronized (cancelLock) {\n"
              "                                    if (!downloadCancelled && loadOperation.isFinished() && !currentFile.exists()) {\n"
              "                                        FileLoader.getInstance(currentAccount).cancelLoadFile(loadOperation.getFileName());\n"
              "                                        FileLoadOperation newLoadOperation = FileLoader.getInstance(currentAccount).loadStreamFile(this, document, null, parentObject, currentOffset, false, getCurrentPriority());\n"
              "                                        if (this.loadOperation != newLoadOperation) {\n"
              "//                                        FileLog.e(\"FileStreamLoadOperation \" + document.id + \" read: changed operation!\");\n"
              "                                            this.loadOperation.removeStreamListener(this);\n"
              "                                            this.loadOperation = newLoadOperation;\n"
              "                                        }\n"
              "                                    }\n"
              "                                }\n"
              "                            }\n")
replace_exact(STREAM,
              "                if (!opened) {\n"
              "//                    FileLog.e(\"FileStreamLoadOperation \" + document.id + \" read return, not opened\");\n"
              "                    return 0;\n"
              "                }\n"
              "                bytesRead = file.read(buffer, offset, availableLength);\n",
              "                if (!opened) {\n"
              "//                    FileLog.e(\"FileStreamLoadOperation \" + document.id + \" read return, not opened\");\n"
              "                    return 0;\n"
              "                }\n"
              "                if (downloadCancelled) {\n"
              "                    long bufferedRemaining = cancelledEndOffset - currentOffset;\n"
              "                    if (bufferedRemaining <= 0) {\n"
              "                        return C.RESULT_END_OF_INPUT;\n"
              "                    }\n"
              "                    availableLength = (int) Math.min((long) availableLength, bufferedRemaining);\n"
              "                }\n"
              "                bytesRead = file.read(buffer, offset, availableLength);\n")
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/Cells/ChatMessageCell.java",
              "                        FileLoader.getInstance(currentAccount).cancelLoadFile(documentAttach);\n"
              "                    } else if (\n"
              "                        currentMessageObject.type == MessageObject.TYPE_TEXT ||",
              "                        org.telegram.messenger.FileStreamLoadOperation.cancelStreamDownload(currentAccount, documentAttach.id);\n"
              "                        FileLoader.getInstance(currentAccount).cancelLoadFile(documentAttach);\n"
              "                    } else if (\n"
              "                        currentMessageObject.type == MessageObject.TYPE_TEXT ||")

replace_exact(STREAM,
              "        synchronized (cancelLock) {\n"
              "            if (downloadCancelled) {\n"
              "                return;\n"
              "            }\n",
              "        synchronized (cancelLock) {\n"
              "            if (!opened || downloadCancelled) {\n"
              "                return;\n"
              "            }\n")
replace_exact(STREAM,
              "                            if (downloadCancelled) {\n"
              "                                latch = null;\n",
              "                            if (downloadCancelled || !opened) {\n"
              "                                latch = null;\n")
replace_exact(STREAM,
              "                        if (downloadCancelled) {\n"
              "                            continue;\n",
              "                        if (downloadCancelled || !opened) {\n"
              "                            continue;\n", 2)
replace_exact(STREAM,
              "                                    if (!downloadCancelled && loadOperation.isFinished() && !currentFile.exists()) {\n",
              "                                    if (opened && !downloadCancelled && loadOperation.isFinished() && !currentFile.exists()) {\n")
replace_exact(STREAM,
              "    public void close() {\n"
              "        FileLog.e(\"FileStreamLoadOperation \" + document.id + \" close me=\" + this);\n"
              "        if (loadOperation != null) {\n"
              "            loadOperation.removeStreamListener(this);\n"
              "        }\n"
              "        if (file != null) {\n"
              "            try {\n"
              "                file.close();\n"
              "            } catch (Exception e) {\n"
              "                FileLog.e(e);\n"
              "            }\n"
              "            file = null;\n"
              "        }\n"
              "        uri = null;\n"
              "        allStreams.remove(document.id, this);\n"
              "        if (opened) {\n"
              "            opened = false;\n"
              "            transferEnded();\n"
              "        }\n"
              "        if (countDownLatch != null) {\n"
              "         //   FileLog.d(\"FileStreamLoadOperation count down\");\n"
              "            countDownLatch.countDown();\n"
              "            countDownLatch = null;\n"
              "        }\n"
              "    }\n",
              "    public void close() {\n"
              "        FileLog.e(\"FileStreamLoadOperation \" + document.id + \" close me=\" + this);\n"
              "        boolean wasOpened;\n"
              "        synchronized (cancelLock) {\n"
              "            wasOpened = opened;\n"
              "            opened = false;\n"
              "        }\n"
              "        if (wasOpened) {\n"
              "            transferEnded();\n"
              "        }\n"
              "        if (loadOperation != null) {\n"
              "            loadOperation.removeStreamListener(this);\n"
              "        }\n"
              "        if (file != null) {\n"
              "            try {\n"
              "                file.close();\n"
              "            } catch (Exception e) {\n"
              "                FileLog.e(e);\n"
              "            }\n"
              "            file = null;\n"
              "        }\n"
              "        uri = null;\n"
              "        allStreams.remove(document.id, this);\n"
              "        if (countDownLatch != null) {\n"
              "         //   FileLog.d(\"FileStreamLoadOperation count down\");\n"
              "            countDownLatch.countDown();\n"
              "            countDownLatch = null;\n"
              "        }\n"
              "    }\n")
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/Cells/ChatMessageCell.java",
              "                        org.telegram.messenger.FileStreamLoadOperation.cancelStreamDownload(currentAccount, documentAttach.id);\n"
              "                        FileLoader.getInstance(currentAccount).cancelLoadFile(documentAttach);\n",
              "                        if (documentAttach != null) {\n"
              "                            org.telegram.messenger.FileStreamLoadOperation.cancelStreamDownload(currentAccount, documentAttach.id);\n"
              "                        }\n"
              "                        FileLoader.getInstance(currentAccount).cancelLoadFile(documentAttach);\n")
print("ok  B6: buffered boundary, all stream requeue paths guarded, account-scoped cancel")
print("ok  B6: buffered playback boundary, synchronized cancel, and no stream requeue after explicit cancel")
print("ok  B6: buffered playback boundary, synchronized cancel, and no stream requeue after explicit cancel")
print("ok  B6: buffered playback boundary and no stream requeue after explicit cancel")


# PDF-05: add only the Plus-specific "Forward without quoting" action.
# Telegram already provides Reply, Copy, Copy Link, Forward, Pin, Translate and text selection;
# this action alone is missing from the stock message menu.
shutil.copy(os.path.join(FILES, "xtel_forward_no_quote.xml"),
            path("TMessagesProj", "src", "main", "res", "drawable", "xtel_forward_no_quote.xml"))
print("ok  PDF-05: forward-without-quote icon copied")

replace_exact("TMessagesProj/src/main/res/values/strings.xml",
              '    <string name="XtelMessageDetailsEmpty">No views or forwards yet.</string>\n',
              '    <string name="XtelMessageDetailsEmpty">No views or forwards yet.</string>\n'
              '    <string name="XtelForwardWithoutQuote">Forward without quoting</string>\n')

replace_exact(CHAT,
              "    public final static int OPTION_XTEL_MESSAGE_DETAILS = 120;\n",
              "    public final static int OPTION_XTEL_MESSAGE_DETAILS = 120;\n"
              "    /** Xtel PDF-05: forward with Telegram's drop_author flag. */\n"
              "    public final static int OPTION_XTEL_FORWARD_WITHOUT_QUOTE = 121;\n")

replace_exact(CHAT,
              "    private MessageObject forwardingMessage;\n",
              "    private MessageObject forwardingMessage;\n"
              "    private boolean xtelForwardWithoutQuote;\n")

replace_exact(CHAT,
              "                if (canForward) {\n"
              "                    items.add(LocaleController.getString(R.string.Forward));\n"
              "                    options.add(OPTION_FORWARD);\n"
              "                    icons.add(R.drawable.msg_forward);\n"
              "                }\n",
              "                if (canForward) {\n"
              "                    items.add(LocaleController.getString(R.string.Forward));\n"
              "                    options.add(OPTION_FORWARD);\n"
              "                    icons.add(R.drawable.msg_forward);\n"
              "                    items.add(LocaleController.getString(R.string.XtelForwardWithoutQuote));\n"
              "                    options.add(OPTION_XTEL_FORWARD_WITHOUT_QUOTE);\n"
              "                    icons.add(R.drawable.xtel_forward_no_quote);\n"
              "                }\n")

replace_exact(CHAT,
              "                        case OPTION_FORWARD:\n"
              "                        case OPTION_REPLY:\n",
              "                        case OPTION_XTEL_FORWARD_WITHOUT_QUOTE:\n"
              "                        case OPTION_FORWARD:\n"
              "                        case OPTION_REPLY:\n")

replace_exact(CHAT,
              "            case OPTION_FORWARD: {\n",
              "            case OPTION_XTEL_FORWARD_WITHOUT_QUOTE: {\n"
              "                if (getMessagesController().isFrozen()) {\n"
              "                    AccountFrozenAlert.show(currentAccount);\n"
              "                    selectedObject = null;\n"
              "                    selectedObjectToEditCaption = null;\n"
              "                    selectedObjectGroup = null;\n"
              "                    return;\n"
              "                }\n"
              "                forwardingMessage = selectedObject;\n"
              "                forwardingMessageGroup = selectedObjectGroup;\n"
              "                Bundle args = new Bundle();\n"
              "                args.putBoolean(\"onlySelect\", true);\n"
              "                args.putInt(\"dialogsType\", DialogsActivity.DIALOGS_TYPE_FORWARD);\n"
              "                args.putInt(\"messagesCount\", 1);\n"
              "                args.putInt(\"hasPoll\", forwardingMessage.isTodo() ? 3 : forwardingMessage.isPoll() ? (forwardingMessage.isPublicPoll() ? 2 : 1) : 0);\n"
              "                if (ChatObject.isMonoForum(currentChat) && ChatObject.canManageMonoForum(currentAccount, currentChat) && currentChat.linked_monoforum_id != 0) {\n"
              "                    args.putLong(\"forward_into_channel\", -currentChat.linked_monoforum_id);\n"
              "                }\n"
              "                args.putBoolean(\"hasInvoice\", forwardingMessage.isInvoice());\n"
              "                args.putBoolean(\"canSelectTopics\", true);\n"
              "                args.putBoolean(\"xtelForwardWithoutQuote\", true);\n"
              "                DialogsActivity fragment = new DialogsActivity(args);\n"
              "                fragment.setDelegate(this);\n"
              "                presentFragment(fragment);\n"
              "                break;\n"
              "            }\n"
              "            case OPTION_FORWARD: {\n")

replace_exact(CHAT,
              "        ArrayList<MessageObject> fmessages = new ArrayList<>();\n",
              "        final boolean xtelDropAuthor = fragment.getArguments() != null && fragment.getArguments().getBoolean(\"xtelForwardWithoutQuote\");\n"
              "        ArrayList<MessageObject> fmessages = new ArrayList<>();\n")

replace_exact(CHAT,
              "getSendMessagesHelper().sendMessage(fmessages, did, false, false, notify, scheduleDate, scheduleRepeatPeriod, null, -1, price == null ? 0 : price, getSendMonoForumPeerId(), getSendMessageSuggestionParams());",
              "getSendMessagesHelper().sendMessage(fmessages, did, xtelDropAuthor, false, notify, scheduleDate, scheduleRepeatPeriod, null, -1, price == null ? 0 : price, getSendMonoForumPeerId(), getSendMessageSuggestionParams());")

replace_exact(CHAT,
              "                    } else {\n"
              "                        chatActivity.showFieldPanelForForward(true, fmessages);\n"
              "                    }\n",
              "                    } else {\n"
              "                        chatActivity.xtelForwardWithoutQuote = xtelDropAuthor;\n"
              "                        chatActivity.showFieldPanelForForward(true, fmessages);\n"
              "                    }\n")

replace_exact(CHAT,
              "                } else {\n"
              "                    showFieldPanelForForward(true, fmessages);\n"
              "                }\n"
              "                if (AndroidUtilities.isTablet()) {\n",
              "                } else {\n"
              "                    xtelForwardWithoutQuote = xtelDropAuthor;\n"
              "                    showFieldPanelForForward(true, fmessages);\n"
              "                }\n"
              "                if (AndroidUtilities.isTablet()) {\n")

replace_exact(CHAT,
              "                messagePreviewParams.updateForward(messageObjectsToForward, dialog_id);\n",
              "                messagePreviewParams.updateForward(messageObjectsToForward, dialog_id);\n"
              "                if (xtelForwardWithoutQuote) {\n"
              "                    messagePreviewParams.hideForwardSendersName = true;\n"
              "                    xtelForwardWithoutQuote = false;\n"
              "                }\n")

print("ok  PDF-05: Forward without quoting uses drop_author for single and multiple destinations")


# PDF-06: returning from Xtel Settings re-applies global tab/layout defaults to the live chat list.
replace_exact(DIALOGS,
              "    public void onResume() {\n"
              "        super.onResume();\n"
              "        listViewTick();\n",
              "    public void onResume() {\n"
              "        super.onResume();\n"
              "        if (viewPages != null) {\n"
              "            if (xtelGhostItem != null) {\n"
              "                boolean xtelGhostEnabled = org.telegram.messenger.XtelChatFolders.ghostMode(currentAccount);\n"
              "                xtelGhostItem.setSelected(xtelGhostEnabled);\n"
              "                xtelGhostItem.setVisibility(xtelGhostEnabled ? View.VISIBLE : View.GONE);\n"
              "            }\n"
              "            updateXtelFolderTitle();\n"
              "            applyXtelLayoutMode();\n"
              "            if (filterTabsView != null) {\n"
              "                filterTabsView.requestLayout();\n"
              "                filterTabsView.invalidate();\n"
              "            }\n"
              "        }\n"
              "        listViewTick();\n")
print("ok  PDF-06: Xtel global settings re-applied when returning to the chat list")


replace_exact("TMessagesProj/src/main/java/org/telegram/messenger/MessageObject.java",
              "    private boolean needDrawAvatarInternal() {\n",
              "    public boolean needDrawAvatarInternal() {\n")

CELL = "TMessagesProj/src/main/java/org/telegram/ui/Cells/ChatMessageCell.java"
replace_exact(CELL,
              "            backgroundWidth = maxChildWidth + dp(31);\n"
              "            return;\n",
              "            backgroundWidth = maxChildWidth + dp(31);\n"
              "            applyXtelFullWidthWidth();\n"
              "            return;\n",
              count=2)
replace_exact(CELL,
              "        if (isCompactIn()) {\n"
              "            // there is no bubble: span exactly the text width so time, labels and reply end 16dp from the edge\n"
              "            backgroundWidth = maxWidth + dp(31);\n"
              "        }\n"
              "    }\n",
              "        if (isCompactIn()) {\n"
              "            // there is no bubble: span exactly the text width so time, labels and reply end 16dp from the edge\n"
              "            backgroundWidth = maxWidth + dp(31);\n"
              "        }\n"
              "        applyXtelFullWidthWidth();\n"
              "    }\n")

replace_exact(CELL,
              "            if (drawInstantViewType == 17) {\n"
              "                x += dp(10) + (instantWidth - photoImage.getImageWidth()) / 2;\n"
              "            }\n"
              "            if (!transitionParams.imageChangeBoundsTransition || transitionParams.updatePhotoImageX) {\n",
              "            if (drawInstantViewType == 17) {\n"
              "                x += dp(10) + (instantWidth - photoImage.getImageWidth()) / 2;\n"
              "            }\n"
              "            if (org.telegram.ui.Components.XtelFullWidth.isEnabled() && mediaBackground && currentMessagesGroup == null && currentPosition == null && currentMessageObject.type != MessageObject.TYPE_ROUND_VIDEO && !currentMessageObject.isAnyKindOfSticker() && !currentMessageObject.isExpiredStory()) {\n"
              "                x = getBackgroundDrawableLeft() + (backgroundWidth - (int) photoImage.getImageWidth()) / 2;\n"
              "            }\n"
              "            if (!transitionParams.imageChangeBoundsTransition || transitionParams.updatePhotoImageX) {\n")

print("ok  PDF-07: full-width target applied before child measurement and media is centered")


# PDF-10: persistent Ghost indicator and quick Proxy/Ghost controls in the main overflow.
# These controls reuse Telegram's existing proxy engine and Xtel's account-scoped Ghost preference.
shutil.copy(os.path.join(FILES, "xtel_ghost_mode.xml"),
            path("TMessagesProj", "src", "main", "res", "drawable", "xtel_ghost_mode.xml"))

replace_exact(DIALOGS,
              "    private ActionBarMenuItem optionsItem;\n",
              "    private ActionBarMenuItem optionsItem;\n"
              "    private ActionBarMenuItem xtelGhostItem;\n")

replace_exact(DIALOGS,
              "            optionsItem.setOnLongClickListener(v -> {\n"
              "                getContactsController().loadGlobalPrivacySetting();\n"
              "                showItemOptions();\n"
              "                return true;\n"
              "            });\n"
              "        }\n\n"
              "        searchItem.setSearchFieldHint(getString(R.string.Search));",
              "            optionsItem.setOnLongClickListener(v -> {\n"
              "                getContactsController().loadGlobalPrivacySetting();\n"
              "                showItemOptions();\n"
              "                return true;\n"
              "            });\n"
              "            xtelGhostItem = menu.addItem(-48, R.drawable.xtel_ghost_mode);\n"
              "            xtelGhostItem.setContentDescription(LocaleController.getString(R.string.XtelGhostMode));\n"
              "            boolean xtelGhostEnabled = org.telegram.messenger.XtelChatFolders.ghostMode(currentAccount);\n"
              "            xtelGhostItem.setSelected(xtelGhostEnabled);\n"
              "            xtelGhostItem.setVisibility(xtelGhostEnabled ? View.VISIBLE : View.GONE);\n"
              "            xtelGhostItem.setOnClickListener(v -> toggleXtelGhostMode());\n"
              "        }\n\n"
              "        searchItem.setSearchFieldHint(getString(R.string.Search));")

replace_exact(DIALOGS,
              "    private void showItemOptions() {\n",
              "    private void toggleXtelGhostMode() {\n"
              "        boolean enabled = !org.telegram.messenger.XtelChatFolders.ghostMode(currentAccount);\n"
              "        org.telegram.messenger.XtelChatFolders.setGhostMode(currentAccount, enabled);\n"
              "        if (xtelGhostItem != null) {\n"
              "            xtelGhostItem.setSelected(enabled);\n"
              "            xtelGhostItem.setVisibility(enabled ? View.VISIBLE : View.GONE);\n"
              "        }\n"
              "    }\n\n"
              "    private void showItemOptions() {\n")

replace_exact(DIALOGS,
              "        if (isArchive()) {\n"
              "            io.add(R.drawable.msg_customize, getString(R.string.ArchiveSettings), () -> presentFragment(new ArchiveSettingsActivity()));\n"
              "            io.add(R.drawable.msg_help, getString(R.string.HowDoesItWork), this::showArchiveHelp);\n"
              "            io.show();\n"
              "            io.setTranslationY(-dp(64));\n"
              "            return;\n"
              "        }\n\n"
              "        final boolean isCurrentThemeDark;",
              "        if (isArchive()) {\n"
              "            io.add(R.drawable.msg_customize, getString(R.string.ArchiveSettings), () -> presentFragment(new ArchiveSettingsActivity()));\n"
              "            io.add(R.drawable.msg_help, getString(R.string.HowDoesItWork), this::showArchiveHelp);\n"
              "            io.show();\n"
              "            io.setTranslationY(-dp(64));\n"
              "            return;\n"
              "        }\n\n"
              "        io.addChecked(org.telegram.messenger.XtelChatFolders.ghostMode(currentAccount), getString(R.string.XtelGhostMode), this::toggleXtelGhostMode);\n"
              "        io.addChecked(org.telegram.messenger.SharedConfig.isProxyEnabled(), getString(R.string.MenuProxyTitle), () -> {\n"
              "            if (org.telegram.messenger.SharedConfig.currentProxy == null) {\n"
              "                if (org.telegram.messenger.SharedConfig.proxyList == null || org.telegram.messenger.SharedConfig.proxyList.isEmpty()) {\n"
              "                    presentFragment(new ProxyListActivity());\n"
              "                    return;\n"
              "                }\n"
              "                org.telegram.messenger.SharedConfig.currentProxy = org.telegram.messenger.SharedConfig.proxyList.get(0);\n"
              "            }\n"
              "            boolean enabled = !org.telegram.messenger.SharedConfig.isProxyEnabled();\n"
              "            android.content.SharedPreferences.Editor proxyEditor = org.telegram.messenger.MessagesController.getGlobalMainSettings().edit();\n"
              "            org.telegram.messenger.SharedConfig.currentProxy.settings.toSharedPreferences(proxyEditor);\n"
              "            proxyEditor.putBoolean(\\\"proxy_enabled\\\", enabled).commit();\n"
              "            org.telegram.tgnet.ConnectionsManager.setProxySettings(enabled, org.telegram.messenger.SharedConfig.currentProxy.settings);\n"
              "            org.telegram.messenger.NotificationCenter.getGlobalInstance().postNotificationName(org.telegram.messenger.NotificationCenter.proxySettingsChanged);\n"
              "            if (proxyDrawable != null) updateProxyButton(true, true);\n"
              "        });\n"
              "        io.addGap();\n\n"
              "        final boolean isCurrentThemeDark;")

print("ok  PDF-10: Ghost top-bar indicator + Ghost/Proxy overflow toggles added")


# PDF-11: reserve action-bar touch targets on both sides of the expanded search field.
replace_exact(DIALOGS,
              "        if (fragmentSearchField != null) {\n            contentView.addView(fragmentSearchField, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 48, Gravity.TOP, 7, -2, 7, 0));\n        }",
              "        if (fragmentSearchField != null) {\n            // Reserve both action-bar edges so the search field cannot cover hamburger or trailing controls in RTL/LTR.\n            contentView.addView(fragmentSearchField, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 48, Gravity.TOP, 56, -2, 56, 0));\n        }")
print("ok  PDF-11: expanded search field no longer covers hamburger or trailing actions")

replace_exact(FILTER_TABS,
              "    private static final float TAB_PADDING_WIDTH = 24;\n"
              "    private static final float TAB_INTERNAL_PADDING = 12.5f;\n",
              "    private static final float TAB_PADDING_WIDTH = 8;\n"
              "    private static final float TAB_INTERNAL_PADDING = 6;\n")
print("ok  PDF-13: compact folder strip and half-size folder title beside Xtel")


# PDF-16: Plus-style selection actions; all forwarding goes through Telegram's native send path.
replace_exact(CHAT,
              "    private final static int xtel_select_all = 74;\n",
              "    private final static int xtel_select_all = 74;\n    private final static int xtel_forward_without_quote = 77;\n    private final static int xtel_save_to_cloud = 78;\n")

replace_exact(CHAT,
              "            actionModeViews.add(actionMode.addItemWithWidth(copy, R.drawable.msg_copy, dp(48), LocaleController.getString(R.string.Copy)));\n"
              "            actionModeViews.add(actionMode.addItemWithWidth(xtel_select_all, R.drawable.xtel_select_all, dp(48), LocaleController.getString(R.string.SelectAll)));\n"
              "            if (!isSavedMessages && getDialogId() != UserObject.VERIFY) {\n",
              "            actionModeViews.add(actionMode.addItemWithWidth(copy, R.drawable.msg_copy, dp(48), LocaleController.getString(R.string.Copy)));\n"
              "            actionModeViews.add(actionMode.addItemWithWidth(xtel_select_all, R.drawable.xtel_select_all, dp(48), LocaleController.getString(R.string.SelectAll)));\n"
              "            if (!isSavedMessages && canForwardMessagesCount > 0) {\n"
              "                actionModeViews.add(actionMode.addItemWithWidth(xtel_save_to_cloud, R.drawable.msg_saved, dp(48), LocaleController.getString(R.string.XtelSaveToCloud)));\n"
              "            }\n"
              "            if (!isSavedMessages && getDialogId() != UserObject.VERIFY) {\n")

replace_exact(CHAT,
              "                actionModeViews.add(actionMode.addItemWithWidth(forward, R.drawable.msg_forward, dp(48), LocaleController.getString(R.string.Forward)));\n"
              "            }\n",
              "                actionModeViews.add(actionMode.addItemWithWidth(forward, R.drawable.msg_forward, dp(48), LocaleController.getString(R.string.Forward)));\n"
              "                if (canForwardMessagesCount > 0) {\n"
              "                    actionModeViews.add(actionMode.addItemWithWidth(xtel_forward_without_quote, R.drawable.xtel_forward_no_quote, dp(48), LocaleController.getString(R.string.XtelForwardWithoutQuote)));\n"
              "                }\n"
              "            }\n")

replace_exact(CHAT,
              "                } else if (id == forward) {\n"
              "                    openForward(true);\n",
              "                } else if (id == xtel_forward_without_quote) {\n"
              "                    openForward(true, true);\n"
              "                } else if (id == xtel_save_to_cloud) {\n"
              "                    xtelSaveSelectedToCloud();\n"
              "                } else if (id == forward) {\n"
              "                    openForward(true);\n")

replace_exact(CHAT,
              "    private void openForward(boolean fromActionBar) {\n",
              "    private void openForward(boolean fromActionBar) {\n"
              "        openForward(fromActionBar, false);\n"
              "    }\n\n"
              "    private void openForward(boolean fromActionBar, boolean withoutQuote) {\n")

replace_exact(CHAT,
              "        args.putBoolean(\"canSelectTopics\", true);\n"
              "        new org.telegram.ui.Components.XtelForwardSheet(getParentActivity(), currentAccount, getResourceProvider(), folderId -> {\n",
              "        args.putBoolean(\"canSelectTopics\", true);\n"
              "        args.putBoolean(\"xtelForwardWithoutQuote\", withoutQuote);\n"
              "        new org.telegram.ui.Components.XtelForwardSheet(getParentActivity(), currentAccount, getResourceProvider(), folderId -> {\n")

replace_exact(CHAT,
              "    private void openForward(boolean fromActionBar) {\n"
              "        openForward(fromActionBar, false);\n"
              "    }\n",
              "    private void xtelSaveSelectedToCloud() {\n"
              "        if (isPeerNoForwards() || hasSelectedNoforwardsMessage() || (selectedMessagesIds[0].size() == 0 && selectedMessagesIds[1].size() == 0)) {\n"
              "            openForward(true);\n"
              "            return;\n"
              "        }\n"
              "        ArrayList<MessageObject> fmessages = new ArrayList<>();\n"
              "        for (int a = 1; a >= 0; a--) {\n"
              "            ArrayList<Integer> ids = new ArrayList<>();\n"
              "            for (int b = 0; b < selectedMessagesIds[a].size(); b++) {\n"
              "                ids.add(selectedMessagesIds[a].keyAt(b));\n"
              "            }\n"
              "            Collections.sort(ids);\n"
              "            for (int b = 0; b < ids.size(); b++) {\n"
              "                MessageObject messageObject = selectedMessagesIds[a].get(ids.get(b));\n"
              "                if (messageObject != null) {\n"
              "                    fmessages.add(messageObject);\n"
              "                }\n"
              "            }\n"
              "        }\n"
              "        if (fmessages.isEmpty()) {\n"
              "            return;\n"
              "        }\n"
              "        final long savedMessagesId = getUserConfig().getClientUserId();\n"
              "        ArrayList<MessagesStorage.TopicKey> targets = new ArrayList<>();\n"
              "        targets.add(MessagesStorage.TopicKey.of(savedMessagesId, 0));\n"
              "        AlertsCreator.ensurePaidMessagesMultiConfirmationTopicKeys(currentAccount, targets, fmessages.size(), prices -> {\n"
              "            for (int a = 1; a >= 0; a--) {\n"
              "                selectedMessagesCanCopyIds[a].clear();\n"
              "                selectedMessagesCanStarIds[a].clear();\n"
              "                selectedMessagesIds[a].clear();\n"
              "            }\n"
              "            hideActionMode();\n"
              "            updatePinnedMessageView(true);\n"
              "            updateVisibleRows();\n"
              "            Long price = prices == null ? 0L : prices.get(savedMessagesId);\n"
              "            getSendMessagesHelper().sendMessage(fmessages, savedMessagesId, false, false, true, 0, 0, null, -1, price == null ? 0 : price, getSendMonoForumPeerId(), getSendMessageSuggestionParams());\n"
              "            createUndoView();\n"
              "            if (undoView != null) {\n"
              "                undoView.showWithAction(savedMessagesId, UndoView.ACTION_FWD_MESSAGES, fmessages.size());\n"
              "            }\n"
              "        });\n"
              "    }\n\n"
              "    private void openForward(boolean fromActionBar) {\n"
              "        openForward(fromActionBar, false);\n"
              "    }\n")

replace_exact(STRINGS,
              '    <string name="XtelForwardWithoutQuote">Forward without quoting</string>\n',
              '    <string name="XtelForwardWithoutQuote">Forward without quoting</string>\n'
              '    <string name="XtelSaveToCloud">Save to Saved Messages</string>\n')
print("ok  PDF-16: add Save to Saved Messages and Forward without quoting to selection bar")



# PDF-18: expose the existing native Rich Article editor with a discoverable label.
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/Components/ChatAttachAlert.java",
              "                        attachButton.setTextAndIcon(LAYOUT_TYPE_RICH, getString(R.string.AttachArticle), GlassTabView.TabAnimation.ARTICLE);\n",
              "                        attachButton.setTextAndIcon(LAYOUT_TYPE_RICH, getString(R.string.XtelRichText), GlassTabView.TabAnimation.ARTICLE);\n")
replace_exact(STRINGS,
              '    <string name="XtelSaveToCloud">Save to Saved Messages</string>\n',
              '    <string name="XtelSaveToCloud">Save to Saved Messages</string>\n'
              '    <string name="XtelRichText">Rich Text</string>\n')
print("ok  PDF-18: Rich Text editor entry labeled in the attachment menu")


# PDF-19: extend the chat overflow with guarded native actions and an existing-folder picker.
replace_exact(CHAT,
              "    private final static int boost_group = 29;\n",
              "    private final static int boost_group = 29;\n"
              "    private final static int xtel_recent_actions = 34;\n"
              "    private final static int xtel_add_members = 35;\n"
              "    private final static int xtel_add_to_folder = 36;\n"
              "    private final static int xtel_add_to_favorites = 37;\n"
              "    private final static int xtel_first_message = 38;\n")

replace_exact(CHAT,
              "            if (!isTopic && !ChatObject.isMonoForum(currentChat)) {\n"
              "                clearHistoryItem = headerItem.lazilyAddSubItem(clear_history, R.drawable.msg_clear,\n"
              "                    LocaleController.getString(UserObject.isBotForum(currentUser) ? R.string.ClearAllHistory : R.string.ClearHistory));\n"
              "            }\n"
              "            boolean addedSettings = false;",
              "            if (!isTopic && !ChatObject.isMonoForum(currentChat)) {\n"
              "                clearHistoryItem = headerItem.lazilyAddSubItem(clear_history, R.drawable.msg_clear,\n"
              "                    LocaleController.getString(UserObject.isBotForum(currentUser) ? R.string.ClearAllHistory : R.string.ClearHistory));\n"
              "            }\n"
              "            if (!isTopic && currentChat != null && (ChatObject.isChannel(currentChat) || currentChat.gigagroup) && (currentChat.creator || ChatObject.hasAdminRights(currentChat))) {\n"
              "                headerItem.lazilyAddSubItem(xtel_recent_actions, R.drawable.msg_log, LocaleController.getString(R.string.XtelRecentActions));\n"
              "            }\n"
              "            if (!isTopic && currentChat != null && ChatObject.canAddUsers(currentChat)) {\n"
              "                headerItem.lazilyAddSubItem(xtel_add_members, R.drawable.msg_addcontact, LocaleController.getString(R.string.XtelAddMembers));\n"
              "            }\n"
              "            if (!isTopic && currentEncryptedChat == null && dialog_id != 0) {\n"
              "                headerItem.lazilyAddSubItem(xtel_add_to_folder, R.drawable.msg_folder, LocaleController.getString(R.string.XtelAddToFolder));\n"
              "                headerItem.lazilyAddSubItem(xtel_add_to_favorites, R.drawable.msg_pin, LocaleController.getString(R.string.XtelAddToFavorites));\n"
              "                headerItem.lazilyAddSubItem(xtel_first_message, R.drawable.msg_go, LocaleController.getString(R.string.XtelFirstMessage));\n"
              "            }\n"
              "            boolean addedSettings = false;")

replace_exact(CHAT,
              "                } else if (id == clear_history || id == delete_chat || id == auto_delete_timer) {\n",
              "                } else if (id == xtel_recent_actions) {\n"
              "                    if (currentChat != null && (ChatObject.isChannel(currentChat) || currentChat.gigagroup) && (currentChat.creator || ChatObject.hasAdminRights(currentChat))) {\n"
              "                        presentFragment(new ChannelAdminLogActivity(currentChat));\n"
              "                    }\n"
              "                } else if (id == xtel_add_members) {\n"
              "                    if (currentChat != null && ChatObject.canAddUsers(currentChat)) {\n"
              "                        Bundle args = new Bundle();\n"
              "                        args.putLong(\"chat_id\", currentChat.id);\n"
              "                        args.putInt(\"type\", ChatUsersActivity.TYPE_USERS);\n"
              "                        args.putInt(\"selectType\", ChatUsersActivity.SELECT_TYPE_MEMBERS);\n"
              "                        presentFragment(new ChatUsersActivity(args));\n"
              "                    }\n"
              "                } else if (id == xtel_add_to_folder) {\n"
              "                    xtelShowFolderPicker();\n"
              "                } else if (id == xtel_add_to_favorites) {\n"
              "                    xtelAddToFavorites();\n"
              "                } else if (id == xtel_first_message) {\n"
              "                    scrollToMessageId(1, 0, false, 0, true, 0);\n"
              "                } else if (id == clear_history || id == delete_chat || id == auto_delete_timer) {\n")

replace_exact(CHAT,
              "    private void clearHistory(boolean overwrite, TLRPC.TL_updates_channelDifferenceTooLong differenceTooLong) {\n",
              "    private void xtelAddDialogToFolder(MessagesController.DialogFilter filter) {\n"
              "        if (filter == null || filter.isDefault() || filter.alwaysShow.contains(dialog_id)) {\n"
              "            return;\n"
              "        }\n"
              "        filter.alwaysShow.add(dialog_id);\n"
              "        filter.neverShow.remove(dialog_id);\n"
              "        FilterCreateActivity.saveFilterToServer(filter, filter.flags, filter.name, filter.entities, filter.title_noanimate, filter.color, filter.alwaysShow, filter.neverShow, filter.pinnedDialogs, false, false, true, true, false, ChatActivity.this, null);\n"
              "        getMessagesController().onFilterUpdate(filter);\n"
              "        UndoView undo = getUndoView();\n"
              "        if (undo != null) {\n"
              "            undo.showWithAction(dialog_id, UndoView.ACTION_ADDED_TO_FOLDER, 1, filter, null, null);\n"
              "        }\n"
              "    }\n\n"
              "    private void xtelShowFolderPicker() {\n"
              "        if (getParentActivity() == null) {\n"
              "            return;\n"
              "        }\n"
              "        ArrayList<MessagesController.DialogFilter> filters = getMessagesController().getDialogFilters();\n"
              "        ArrayList<MessagesController.DialogFilter> available = new ArrayList<>();\n"
              "        for (int i = 0; i < filters.size(); i++) {\n"
              "            MessagesController.DialogFilter filter = filters.get(i);\n"
              "            if (filter != null && !filter.isDefault()) {\n"
              "                available.add(filter);\n"
              "            }\n"
              "        }\n"
              "        if (available.isEmpty()) {\n"
              "            presentFragment(new FiltersSetupActivity());\n"
              "            return;\n"
              "        }\n"
              "        String[] names = new String[available.size()];\n"
              "        for (int i = 0; i < available.size(); i++) {\n"
              "            names[i] = available.get(i).name == null ? \"\" : available.get(i).name;\n"
              "        }\n"
              "        new AlertDialog.Builder(getParentActivity())\n"
              "                .setTitle(R.string.XtelAddToFolder)\n"
              "                .setItems(names, (dialog, which) -> {\n"
              "                    if (which >= 0 && which < available.size()) {\n"
              "                        xtelAddDialogToFolder(available.get(which));\n"
              "                    }\n"
              "                }).show();\n"
              "    }\n\n"
              "    private void xtelAddToFavorites() {\n"
              "        // The Xtel Favourites preset is defined as the account's pinned chats.\n"
              "        boolean pinned = getMessagesController().pinDialog(dialog_id, true, null, -1);\n"
              "        UndoView undo = getUndoView();\n"
              "        if (pinned && undo != null) {\n"
              "            undo.showWithAction(0, UndoView.ACTION_PIN_DIALOGS, 1, 1600, null, null);\n"
              "        }\n"
              "    }\n\n"
              "    private void clearHistory(boolean overwrite, TLRPC.TL_updates_channelDifferenceTooLong differenceTooLong) {\n")

replace_exact(STRINGS,
              '    <string name="XtelRichText">Rich Text</string>\n',
              '    <string name="XtelRichText">Rich Text</string>\n'
              '    <string name="XtelRecentActions">Recent Actions</string>\n'
              '    <string name="XtelAddMembers">Add Members</string>\n'
              '    <string name="XtelAddToFolder">Add to Folder</string>\n'
              '    <string name="XtelAddToFavorites">Add to Favorites</string>\n'
              '    <string name="XtelFirstMessage">Go to First Message</string>\n')
print("ok  PDF-19: Recent Actions, Add Members, Folder/Favorites and First Message actions added")


# PDF-20 audit: account-scope the global streaming registry.
replace_exact(STREAM,
              "    public static final ConcurrentHashMap<Long, FileStreamLoadOperation> allStreams = new ConcurrentHashMap<>();\n",
              "    public static final ConcurrentHashMap<String, FileStreamLoadOperation> allStreams = new ConcurrentHashMap<>();\n"
              "    private static String streamKey(int account, long documentId) {\n"
              "        return account + \":\" + documentId;\n"
              "    }\n\n"
              "    public static FileStreamLoadOperation getStream(int account, long documentId) {\n"
              "        return allStreams.get(streamKey(account, documentId));\n"
              "    }\n")

replace_exact(STREAM,
              "            allStreams.put(document.id, this);\n",
              "            allStreams.put(streamKey(currentAccount, document.id), this);\n")

replace_exact(STREAM,
              "        allStreams.remove(document.id, this);\n",
              "        allStreams.remove(streamKey(currentAccount, document.id), this);\n",
              count=1)

replace_exact(STREAM,
              "        FileStreamLoadOperation stream = allStreams.get(documentId);\n",
              "        FileStreamLoadOperation stream = getStream(account, documentId);\n")

replace_exact("TMessagesProj/src/main/java/org/telegram/messenger/FileLoader.java",
              "            stream = FileStreamLoadOperation.allStreams.get(documentId);\n",
              "            stream = FileStreamLoadOperation.getStream(currentAccount, documentId);\n")
print("ok  PDF-20 audit: stream registry scoped to account + document ID")


replace_exact(STRINGS,
              '    <string name="XtelRichText">Rich Text</string>\n',
              '    <string name="XtelRichText">Rich Text</string>\n'
              '    <string name="XtelSendTo">Send to...</string>\n')
print("ok  PDF-20 audit: Forward sheet search hint localized")

print("ALL PATCHES APPLIED")
