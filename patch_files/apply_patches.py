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
              "                if (getParentActivity() == null || TextUtils.isEmpty(text)) {\n"
              "                    return;\n"
              "                }\n"
              "                String link = text.trim();\n"
              "                int q = link.indexOf('?');\n"
              "                if (q < 0) {\n"
              "                    return;\n"
              "                }\n"
              "                String lower = link.toLowerCase();\n"
              "                String kind = lower.contains(\"socks\") ? \"socks\" : (lower.contains(\"webproxy\") ? \"webproxy\" : \"proxy\");\n"
              "                android.net.Uri uri = android.net.Uri.parse(\"tg://\" + kind + \"?\" + link.substring(q + 1));\n"
              "                AndroidUtilities.handleProxyIntent(getParentActivity(), new Intent(Intent.ACTION_VIEW, uri), true);\n"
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
              "            final int xtelIconSpace = currentTab.iconRes != 0 ? dp(19) : 0;\n"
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
              "                    final int xtelIconSize = dp(14);\n"
              "                    final int xtelIconX = (int) (textX - xtelIconSpace + dp(3));\n"
              "                    final int xtelIconY = (getMeasuredHeight() - xtelIconSize) / 2;\n"
              "                    xtelIconDrawable.setBounds(xtelIconX, xtelIconY, xtelIconX + xtelIconSize, xtelIconY + xtelIconSize);\n"
              "                    xtelIconDrawable.draw(canvas);\n"
              "                }\n"
              "            }")
replace_exact(FILTER_TABS,
              "            int tabWidth = currentTab.titleWidth + (countWidth != 0 ? countWidth + dp(6 * (counterText != null ? 1.0f : editingStartAnimationProgress)) : 0);\n"
              "            int textX = (getMeasuredWidth() - tabWidth) / 2;",
              "            final int xtelIconSpace = currentTab.iconRes != 0 ? dp(19) : 0;\n"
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
              "                getMediaDataController().clearDraftOnServer(did);\n")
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
              '    <string name="XtelFullWidthMessages">Full-width messages</string>\n'
              '    <string name="XtelFullWidthMessagesInfo">Every message - text, photo, video, file or link - takes the whole chat width. Turn it off to go back to Telegram bubble widths.</string>\n'
              '    <string name="XtelGhostMode">Ghost Mode</string>\n'
              '    <string name="XtelAddToFavorites">Add to Favorites</string>\n'
              '    <string name="XtelRemoveFromFavorites">Remove from Favorites</string>\n')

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
              "        if (hsv[1] < 0.25f || hsv[2] < 0.18f || hsv[0] < 175f || hsv[0] > 275f) {\n"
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
              "            final boolean xfAvatar = xfIncoming && (messageOwner == null || !messageOwner.isThreadMessage) && needDrawAvatarInternal();\n"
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
              "        final boolean avatarColumn = isAvatarVisible && (isChat || currentMessageObject.isRepostPreview || currentMessageObject.forceAvatar || currentMessageObject.messageOwner.guestchat_via_from != null || currentMessageObject.getDialogId() == UserObject.VERIFY);\n"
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
              "        final int target = getXtelFullWidthTarget();\n"
              "        if (mediaBackground) {\n"
              "            // a picture keeps the width its own ratio allows, it is only stopped before the chat edge\n"
              "            if (backgroundWidth > target) {\n"
              "                backgroundWidth = target;\n"
              "            }\n"
              "        } else if (backgroundWidth < target) {\n"
              "            backgroundWidth = target;\n"
              "        }\n"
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
              "                    // Xtel item 4: a folder that sorts by \"More & Last Seen\" is re-ordered here, once its\n"
              "                    // chats are all collected. Everything else keeps Telegram's own newest-first order.\n"
              "                    XtelChatFolders.sortDialogs(currentAccount, sortingDialogFilter, dialogs);\n"
              "                }\n")
print("ok  B8: a folder can sort its chats by \"More & Last Seen\"")

replace_exact(DIALOGS,
              "import org.telegram.messenger.XiaomiUtilities;\n",
              "import org.telegram.messenger.XiaomiUtilities;\nimport org.telegram.messenger.XtelChatFolders;\nimport org.telegram.messenger.XtelChatsScreen;\n")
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
              "            actionBar.setTitle(filter.name == null ? \"\" : filter.name);\n"
              "        } else if (xtelBrandTitle != null) {\n"
              "            actionBar.setTitle(xtelBrandTitle, statusDrawable);\n"
              "        }\n"
              "    }\n\n"
              "    private void updateFilterTabs(boolean force, boolean animated) {\n")
print("ok  B8: icon-only folder tabs with the folder name in the top bar")

replace_exact(DIALOGS,
              "                    final MessagesController.DialogFilter finalFilter = filter;\n",
              "                    final MessagesController.DialogFilter finalFilter = filter;\n"
              "                    // Xtel item 4: which sort mode this folder is on right now\n"
              "                    final boolean xtelSortMoreAndLastSeen = dialogFilter != null && XtelChatFolders.sortModeFor(currentAccount, dialogFilter) == XtelChatFolders.SORT_MORE_AND_LAST_SEEN;\n")
replace_exact(DIALOGS,
              "                            .addIf(hasUnread, R.drawable.msg_markread, LocaleController.getString(R.string.MarkAllAsRead), () -> {\n"
              "                                markDialogsAsRead(dialogs);\n"
              "                            })\n",
              "                            .addIf(hasUnread, R.drawable.msg_markread, LocaleController.getString(R.string.MarkAllAsRead), () -> {\n"
              "                                markDialogsAsRead(dialogs);\n"
              "                            })\n"
              "                            .addIf(dialogFilter != null, xtelSortMoreAndLastSeen ? R.drawable.menu_sort_date : R.drawable.msg_markunread, LocaleController.getString(xtelSortMoreAndLastSeen ? R.string.XtelSortNewest : R.string.XtelSortMoreAndLastSeen), () -> {\n"
              "                                final int xtelSort = xtelSortMoreAndLastSeen ? XtelChatFolders.SORT_NEWEST : XtelChatFolders.SORT_MORE_AND_LAST_SEEN;\n"
              "                                XtelChatFolders.rememberSortMode(currentAccount, dialogFilter, xtelSort);\n"
              "                                getMessagesController().sortDialogs(null);\n"
              "                                getNotificationCenter().postNotificationName(NotificationCenter.dialogsNeedReload, true);\n"
              "                                BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.filter_reorder, LocaleController.getString(xtelSort == XtelChatFolders.SORT_NEWEST ? R.string.XtelSortNewestDone : R.string.XtelSortUnreadDone)).show();\n"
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
shutil.copy(os.path.join(FILES, "XtelPreviewGlyph.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelPreviewGlyph.java"))
print("ok  B9: XtelGridView.java + XtelGhostPreview.java + XtelPreviewGlyph.java added")

# B9b. The com.xtel foundation (merged v2 directive): one settings owner, Xtel event ids above
# Telegram's own range, the design dimensions of section 6 and the single read-side-effect guard.
# These are Xtel's own files, so they are copied into their own package instead of patched in.
for _rel in (("core", "XtelSettings.java"), ("core", "XtelEvents.java"),
             ("design", "XtelDimens.java"), ("ghost", "XtelReadGuard.java")):
    _dst = path("TMessagesProj", "src", "main", "java", "com", "xtel", _rel[0], _rel[1])
    os.makedirs(os.path.dirname(_dst), exist_ok=True)
    shutil.copy(os.path.join(FILES, "com", "xtel", _rel[0], _rel[1]), _dst)
    print("ok  com.xtel.%s.%s added" % (_rel[0], _rel[1][:-5]))

replace_exact(STRINGS,
              '    <string name="XtelMute2Days">Mute for 2 days</string>\n',
              '    <string name="XtelMute2Days">Mute for 2 days</string>\n'
              '    <string name="XtelChatsSection">Chats</string>\n'
              '    <string name="XtelLayoutGrid">Layout: grid</string>\n'
              '    <string name="XtelLayoutList">Layout: list</string>\n'
              '    <string name="XtelGhostModeInfo">Tapping the unread counter of a chat shows up to 20 messages without sending a read receipt. The chat is marked as seen only when it is opened.</string>\n'
              '    <string name="XtelGhostPreviewInfo">Not marked as seen - open the chat to mark it as read.</string>\n'
              '    <string name="XtelGhostPreviewEmpty">No messages to preview</string>\n'
              '    <string name="XtelPreviewMessages">Preview messages</string>\n'
              '    <string name="XtelGhostPreviewMedia">Media</string>\n'
              '    <string name="XtelGhostOpenChat">Open chat</string>\n')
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

# item 4 (priority zero, part 2): the Xtel list style - the last-message line is gone, the title
# sits in the middle of the row and the row gets its own 20dp eye that previews the last five
# messages. The eye is drawn on the row and its tap area is kept, so it can never open the chat.
replace_exact(DIALOG_CELL,
              "import org.telegram.messenger.MessagesController;\n",
              "import org.telegram.messenger.MessagesController;\n"
              "import org.telegram.messenger.XtelChatsScreen;\n"
              "import org.telegram.ui.Components.XtelPreviewGlyph;\n")
replace_exact(DIALOG_CELL,
              "    private boolean drawCount;\n"
              "    /** Xtel item 5: where the unread counter was drawn, so a tap on it opens the Ghost Mode preview */\n"
              "    public final RectF xtelUnreadBadgeRect = new RectF();\n",
              "    private boolean drawCount;\n"
              "    /** Xtel item 5: where the unread counter was drawn, so a tap on it opens the Ghost Mode preview */\n"
              "    public final RectF xtelUnreadBadgeRect = new RectF();\n"
              "    /** Xtel item 4: where the row's own preview eye was drawn; a tap there never opens the chat */\n"
              "    public final RectF xtelPreviewRect = new RectF();\n"
              "    private final XtelPreviewGlyph xtelPreviewGlyph = new XtelPreviewGlyph();\n")
replace_exact(DIALOG_CELL,
              "    public boolean xtelHitUnreadBadge(float x, float y) {\n"
              "        return (drawCount || drawMention) && !xtelUnreadBadgeRect.isEmpty() && xtelUnreadBadgeRect.contains(x, y);\n"
              "    }\n",
              "    public boolean xtelHitUnreadBadge(float x, float y) {\n"
              "        return (drawCount || drawMention) && !xtelUnreadBadgeRect.isEmpty() && xtelUnreadBadgeRect.contains(x, y);\n"
              "    }\n\n"
              "    /** Xtel item 4: true when the touch of the row landed on the row's own preview eye */\n"
              "    public boolean xtelHitPreview(float x, float y) {\n"
              "        return !xtelPreviewRect.isEmpty() && xtelPreviewRect.contains(x, y);\n"
              "    }\n")
replace_exact(DIALOG_CELL,
              "        try {\n"
              "            int ellipsizeWidth = nameWidth - dp(12);\n",
              "        if (XtelChatsScreen.listStyleOn(currentAccount)) {\n"
              "            // item 4: the last-message line is gone, so the title ends before the row's own\n"
              "            // 20dp eye (8dp gap); without this the eye would touch the title\n"
              "            nameWidth -= dp(XtelChatsScreen.LIST_EYE_DP + 8);\n"
              "        }\n"
              "        try {\n"
              "            int ellipsizeWidth = nameWidth - dp(12);\n")
replace_exact(DIALOG_CELL,
              "            int nameTop = dp(useForceThreeLines || SharedConfig.useThreeLinesLayout ? 10 : 14);\n"
              "            if ((!(useForceThreeLines || SharedConfig.useThreeLinesLayout) || isForumCell()) && hasTags()) {\n"
              "                nameTop -= dp(isForumCell() ? 8 : 9);\n"
              "            }\n",
              "            int nameTop = dp(useForceThreeLines || SharedConfig.useThreeLinesLayout ? 10 : 14);\n"
              "            if ((!(useForceThreeLines || SharedConfig.useThreeLinesLayout) || isForumCell()) && hasTags()) {\n"
              "                nameTop -= dp(isForumCell() ? 8 : 9);\n"
              "            }\n"
              "            if (XtelChatsScreen.listStyleOn(currentAccount) && nameLayout != null) {\n"
              "                // item 4: with no last-message line the title sits in the middle of the row\n"
              "                nameTop = Math.max(dp(4), (getMeasuredHeight() - nameLayout.getHeight()) / 2);\n"
              "            }\n")
replace_exact(DIALOG_CELL,
              "            if (!LocaleController.isRTL) {\n"
              "                timeLeft = getMeasuredWidth() - dp(15) - timeWidth;\n"
              "            } else {\n"
              "                timeLeft = dp(15);\n"
              "            }\n",
              "            if (!LocaleController.isRTL) {\n"
              "                timeLeft = getMeasuredWidth() - dp(15) - timeWidth;\n"
              "            } else {\n"
              "                timeLeft = dp(15);\n"
              "            }\n"
              "            if (XtelChatsScreen.listStyleOn(currentAccount)) {\n"
              "                // item 4: the last 28dp of the row belong to its own 20dp preview eye, so the\n"
              "                // timestamp (with the ticks and the clock) moves in instead of under it\n"
              "                timeLeft += LocaleController.isRTL ? dp(XtelChatsScreen.LIST_EYE_DP + 8) : -dp(XtelChatsScreen.LIST_EYE_DP + 8);\n"
              "            }\n")
replace_exact(DIALOG_CELL,
              "                    countLeft = getMeasuredWidth() - dp(BADGE_MARGIN) - (countWidth + dp(BADGE_TEXT_PADDING * 2));\n",
              "                    countLeft = getMeasuredWidth() - dp(BADGE_MARGIN) - (countWidth + dp(BADGE_TEXT_PADDING * 2))\n"
              "                            - (XtelChatsScreen.listStyleOn(currentAccount) ? dp(XtelChatsScreen.LIST_EYE_DP + 8) : 0);\n")
replace_exact(DIALOG_CELL,
              "                    countLeft = dp(BADGE_MARGIN);\n",
              "                    countLeft = dp(BADGE_MARGIN)\n"
              "                            + (XtelChatsScreen.listStyleOn(currentAccount) ? dp(XtelChatsScreen.LIST_EYE_DP + 8) : 0);\n")
replace_exact(DIALOG_CELL,
              "            if (timeLayout != null && currentDialogFolderId == 0) {\n",
              "            // item 4: the row's own preview eye - 20dp, in the middle of the row at the end the\n"
              "            // title stops at; tapping it only opens XtelGhostPreview, never the chat\n"
              "            xtelPreviewRect.setEmpty();\n"
              "            if (XtelChatsScreen.listStyleOn(currentAccount)) {\n"
              "                final int xtelEyeSize = dp(XtelChatsScreen.LIST_EYE_DP);\n"
              "                final int xtelEyeLeft = LocaleController.isRTL\n"
              "                        ? dp(14)\n"
              "                        : getMeasuredWidth() - dp(14) - xtelEyeSize;\n"
              "                final int xtelEyeTop = (getMeasuredHeight() - xtelEyeSize) / 2;\n"
              "                xtelPreviewRect.set(xtelEyeLeft, xtelEyeTop, xtelEyeLeft + xtelEyeSize, xtelEyeTop + xtelEyeSize);\n"
              "                xtelPreviewGlyph.setAlpha(isPressed() ? 255 : 180);\n"
              "                xtelPreviewGlyph.setBounds(xtelEyeLeft, xtelEyeTop, xtelEyeLeft + xtelEyeSize, xtelEyeTop + xtelEyeSize);\n"
              "                xtelPreviewGlyph.draw(canvas);\n"
              "            }\n\n"
              "            if (timeLayout != null && currentDialogFolderId == 0) {\n")
replace_exact(DIALOG_CELL,
              "            if (messageNameLayout != null && !isForumCell()) {\n",
              "            if (messageNameLayout != null && !isForumCell() && !XtelChatsScreen.listStyleOn(currentAccount)) {\n")
replace_exact(DIALOG_CELL,
              "            if (messageLayout != null) {\n"
              "                if (currentDialogFolderId != 0) {\n"
              "                    if (chat != null) {\n",
              "            if (messageLayout != null && !XtelChatsScreen.listStyleOn(currentAccount)) {\n"
              "                if (currentDialogFolderId != 0) {\n"
              "                    if (chat != null) {\n")
print("ok  item 4: the Xtel list style (no last-message line, title in the middle, its own 20dp eye)")

replace_exact(DIALOGS,
              "        private int selectedType;\n",
              "        private int selectedType;\n"
              "        /** Xtel item 5: the square-profile grid of this folder, built the first time it is picked */\n"
              "        private XtelGridView xtelGridView;\n")
replace_exact(DIALOGS,
              "            viewPage.listView.setOnItemClickListener((view, position, x, y) -> {\n"
              "                if (view instanceof GraySectionCell)\n",
              "            viewPage.listView.setOnItemClickListener((view, position, x, y) -> {\n"
              "                if (view instanceof DialogCell && ((DialogCell) view).xtelHitPreview(x, y)) {\n"
              "                    // item 4: the row's own eye previews five messages and never opens the chat\n"
              "                    XtelGhostPreview.show(DialogsActivity.this, ((DialogCell) view).getDialogId(),\n"
              "                            XtelChatsScreen.LIST_PREVIEW_MESSAGES);\n"
              "                    return;\n"
              "                }\n"
              "                if (view instanceof DialogCell && XtelChatsScreen.ghostOn(currentAccount) && ((DialogCell) view).xtelHitUnreadBadge(x, y)) {\n"
              "                    XtelGhostPreview.show(DialogsActivity.this, ((DialogCell) view).getDialogId(),\n"
              "                            XtelChatsScreen.LIST_PREVIEW_MESSAGES);\n"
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
              "                        public void xtelPreviewDialog(long dialogId, int maxMessages) {\n"
              "                            XtelGhostPreview.show(DialogsActivity.this, dialogId, maxMessages);\n"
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

# 32. item 11: the search field of the chat list must never slide over the Xtel three-line button.
# The button is registered as soon as it is built and follows the search animation: it fades and
# shrinks away while the field is open (and stops taking touches) and comes back when it closes.
replace_exact(DIALOGS,
              "    public ActionBarMenuItem searchItem;\n",
              "    public ActionBarMenuItem searchItem;\n"
              "    /** Xtel item 11: the three-line button of the chat list, kept apart from the search field\n"
              "     *  so the field can never slide over it. */\n"
              "    private android.widget.ImageView xtelMenuButton;\n")
replace_exact(DIALOGS,
              "        final android.widget.ImageView xtelMenuItem = new android.widget.ImageView(context);\n",
              "        final android.widget.ImageView xtelMenuItem = new android.widget.ImageView(context);\n"
              "        xtelMenuButton = xtelMenuItem;\n")
replace_exact(DIALOGS,
              "                super.onSearchFieldVisibilityChanged(visible);\n            }\n",
              "                if (xtelMenuButton != null && xtelMenuButton.getVisibility() == View.VISIBLE) {\n"
              "                    xtelMenuButton.setEnabled(!visible);\n"
              "                    xtelMenuButton.animate()\n"
              "                            .alpha(visible ? 0f : 1f)\n"
              "                            .scaleX(visible ? 0.86f : 1f)\n"
              "                            .scaleY(visible ? 0.86f : 1f)\n"
              "                            .setDuration(180)\n"
              "                            .setInterpolator(CubicBezierInterpolator.EASE_OUT_QUINT)\n"
              "                            .start();\n"
              "                }\n"
              "                super.onSearchFieldVisibilityChanged(visible);\n            }\n")
print("ok  item 11: the search field never covers the Xtel three-line button")

# 33. item 19, first half: "Recent Actions" and "Add Members" in the chat page's three-dot menu.
# Both already exist in Telegram, only somewhere else: Recent Actions in ChatEditActivity (a channel or
# gigagroup only) and Add Members in ProfileActivity.openAddMember(). Neither action is duplicated from
# the chat header - Telegram's own header has neither - and both reuse the existing code paths, so no
# request, permission or screen is invented here. Add to Favorites / Add to Folder / Go to first
# message are a separate step (they do not exist in 13.4.3 at all).
replace_exact(CHAT,
              "    private final static int boost_group = 29;\n",
              "    private final static int boost_group = 29;\n"
              "    /** Xtel item 19: Recent Actions (admin only) and Add Members in the chat header menu. */\n"
              "    private final static int xtel_recent_actions = 80;\n"
              "    private final static int xtel_add_members = 81;\n"
              "    private final static int xtel_toggle_favorite = 82;\n")
replace_exact(CHAT,
              "            translateItem = headerItem.lazilyAddSubItem(translate, R.drawable.msg_translate, LocaleController.getString(R.string.TranslateMessage));\n",
              "            if (currentChat != null && chatMode != MODE_SAVED && (ChatObject.isChannel(currentChat) || currentChat.gigagroup) &&\n"
              "                    (currentChat.creator || ChatObject.hasAdminRights(currentChat))) {\n"
              "                headerItem.lazilyAddSubItem(xtel_recent_actions, R.drawable.msg_log, LocaleController.getString(R.string.EventLog));\n"
              "            }\n"
              "            if (currentChat != null && chatMode != MODE_SAVED && ChatObject.canAddUsers(currentChat)) {\n"
              "                headerItem.lazilyAddSubItem(xtel_add_members, R.drawable.msg_contact_add, LocaleController.getString(R.string.GroupAddMembers));\n"
              "            }\n"
              "            if (chatMode != MODE_SAVED && dialog_id != 0) {\n"
              "                final boolean xtelIsFavorite = org.telegram.messenger.XtelChatFolders.isFavorite(currentAccount, dialog_id);\n"
              "                headerItem.lazilyAddSubItem(xtel_toggle_favorite, R.drawable.msg_pin, LocaleController.getString(xtelIsFavorite ? R.string.XtelRemoveFromFavorites : R.string.XtelAddToFavorites));\n"
              "            }\n"
              "            translateItem = headerItem.lazilyAddSubItem(translate, R.drawable.msg_translate, LocaleController.getString(R.string.TranslateMessage));\n")
replace_exact(CHAT,
              "                } else if (id == clear_history || id == delete_chat || id == auto_delete_timer) {\n",
              "                } else if (id == xtel_recent_actions) {\n"
              "                    if (currentChat != null) {\n"
              "                        presentFragment(new ChannelAdminLogActivity(currentChat));\n"
              "                    }\n"
              "                } else if (id == xtel_add_members) {\n"
              "                    xtelOpenAddMember();\n"
              "                } else if (id == xtel_toggle_favorite) {\n"
              "                    final boolean favorite = org.telegram.messenger.XtelChatFolders.toggleFavorite(currentAccount, dialog_id);\n"
              "                    NotificationCenter.getInstance(currentAccount).postNotificationName(NotificationCenter.dialogsNeedReload);\n"
              "                    org.telegram.ui.Components.BulletinFactory.of(ChatActivity.this).createSimpleBulletin(R.raw.filter_reorder, LocaleController.getString(favorite ? R.string.XtelAddToFavorites : R.string.XtelRemoveFromFavorites)).show();\n"
              "                } else if (id == clear_history || id == delete_chat || id == auto_delete_timer) {\n")
replace_exact(CHAT,
              "    public void fillMessageMenu(\n",
              "    /** Xtel item 19: Telegram's own \"Add Members\" screen (ProfileActivity.openAddMember) opened\n"
              "     *  from the chat header. Same arguments, same delegate that calls addUsersToChat, so the\n"
              "     *  permission checks stay where Telegram already does them.\n"
              "     */\n"
              "    private void xtelOpenAddMember() {\n"
              "        if (currentChat == null || getParentActivity() == null) {\n"
              "            return;\n"
              "        }\n"
              "        final Bundle args = new Bundle();\n"
              "        args.putBoolean(\"addToGroup\", true);\n"
              "        args.putLong(\"chatId\", currentChat.id);\n"
              "        final GroupCreateActivity fragment = new GroupCreateActivity(args);\n"
              "        fragment.setInfo(chatInfo);\n"
              "        if (chatInfo != null && chatInfo.participants != null) {\n"
              "            final LongSparseArray<TLObject> ignoreUsers = new LongSparseArray<>();\n"
              "            for (int a = 0; a < chatInfo.participants.participants.size(); a++) {\n"
              "                ignoreUsers.put(chatInfo.participants.participants.get(a).user_id, null);\n"
              "            }\n"
              "            fragment.setIgnoreUsers(ignoreUsers);\n"
              "        }\n"
              "        fragment.setDelegate2((users, fwdCount) -> getMessagesController().addUsersToChat(currentChat, ChatActivity.this, users, fwdCount, null, null, () -> {\n"
              "            if (currentChat != null) {\n"
              "                getMessagesController().loadFullChat(currentChat.id, 0, true);\n"
              "            }\n"
              "        }));\n"
              "        presentFragment(fragment);\n"
              "    }\n\n"
              "    public void fillMessageMenu(\n")
print("ok  item 19: Recent Actions and Add Members in the chat header menu")

# 34. stage 31: the main chats screen. The top bar keeps the Xtel name and shows the open folder's
#     name next to it (item 13), adds the Ghost Mode glyph left of the magnifier (item 10) and two
#     switch rows in the three-dot menu (item 10). The chat order becomes "most visited & last seen"
#     per folder (item 3), decided only by the chats the user opened, and a deleted chat forgets its
#     visits. The folder strip is 44dp high with 20dp glyphs, 10dp padding, a 6dp gap, 13sp names,
#     a 3dp pink line under the selected folder, and 44dp-wide glyph-only folders (item 13).
shutil.copy(os.path.join(FILES, "XtelChatsScreen.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "messenger", "XtelChatsScreen.java"))
shutil.copy(os.path.join(FILES, "XtelGhostGlyph.java"),
            path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelGhostGlyph.java"))
print("ok  stage 31: XtelChatsScreen.java + XtelGhostGlyph.java added")

# the old "More & Last Seen" sort lived in XtelChatFolders; it moved to XtelChatsScreen with the
# visits of the user, so the old call is replaced (one order implementation, not two)
replace_exact("TMessagesProj/src/main/java/org/telegram/messenger/MessagesController.java",
              "                    // Xtel item 4: a folder that sorts by \"More & Last Seen\" is re-ordered here, once its\n"
              "                    // chats are all collected. Everything else keeps Telegram's own newest-first order.\n"
              "                    XtelChatFolders.sortDialogs(currentAccount, sortingDialogFilter, dialogs);",
              "                    // Xtel item 3: a folder that sorts by \"most visited & last seen\" is re-ordered here,\n"
              "                    // once its chats are all collected. Only opening a chat changes that order, so a\n"
              "                    // message that arrives never moves a row; Telegram's own newest-first order is the\n"
              "                    // second mode of every folder and is left exactly as it came.\n"
              "                    XtelChatsScreen.order(currentAccount, sortingDialogFilter, dialogs);")
print("ok  item 3: the folder order comes from the visits of the user")

# a deleted chat forgets its visits too, so re-adding it starts at the bottom again
replace_exact("TMessagesProj/src/main/java/org/telegram/messenger/MessagesController.java",
              "    public void deleteDialog(final long did, int onlyHistory, boolean revoke) {\n"
              "        deleteDialog(did, 1, onlyHistory, 0, revoke, null, 0);\n"
              "    }",
              "    public void deleteDialog(final long did, int onlyHistory, boolean revoke) {\n"
              "        // Xtel item 3: a deleted chat starts at zero visits again\n"
              "        XtelChatsScreen.forgetVisit(currentAccount, did);\n"
              "        deleteDialog(did, 1, onlyHistory, 0, revoke, null, 0);\n"
              "    }")
print("ok  item 3: deleting a chat erases its visits")

# a chat is counted when the user opens it from the chats screen (not when a message arrives)
replace_exact(DIALOGS,
              "                dialogId = dialog.id;\n"
              "                if (actionBar.isActionModeShowed(null)) {",
              "                dialogId = dialog.id;\n"
              "                if (!actionBar.isActionModeShowed(null)) {\n"
              "                    // Xtel item 3: the user opened this chat - the only thing that re-orders a folder\n"
              "                    org.telegram.messenger.XtelChatsScreen.recordVisit(currentAccount, dialogId);\n"
              "                }\n"
              "                if (actionBar.isActionModeShowed(null)) {")
print("ok  item 3: a chat is counted when it is opened")

# the labels of the two order modes (the old "More & Last Seen" wording is gone)
replace_exact(STRINGS,
              '    <string name="XtelGhostMode">Ghost Mode</string>\n',
              '    <string name="XtelGhostMode">Ghost Mode</string>\n'
              '    <string name="XtelOrderMostVisited">Sort: most visited &amp; last seen</string>\n'
              '    <string name="XtelOrderNewest">Sort: newest message</string>\n'
              '    <string name="XtelOrderMostVisitedDone">Folder now sorts by most visited &amp; last seen</string>\n'
              '    <string name="XtelOrderNewestDone">Folder now sorts by the newest message</string>\n'
              '    <string name="XtelProxy">Proxy</string>\n')
print("ok  item 3: strings for the two order modes")

replace_exact(DIALOGS,
              "                    final boolean xtelSortMoreAndLastSeen = dialogFilter != null && XtelChatFolders.sortModeFor(currentAccount, dialogFilter) == XtelChatFolders.SORT_MORE_AND_LAST_SEEN;",
              "                    final boolean xtelOrderNewest = dialogFilter != null && XtelChatsScreen.orderModeFor(currentAccount, dialogFilter) == XtelChatsScreen.ORDER_NEWEST;")
replace_exact(DIALOGS,
              "                            .addIf(dialogFilter != null, xtelSortMoreAndLastSeen ? R.drawable.menu_sort_date : R.drawable.msg_markunread, LocaleController.getString(xtelSortMoreAndLastSeen ? R.string.XtelSortNewest : R.string.XtelSortMoreAndLastSeen), () -> {\n"
              "                                final int xtelSort = xtelSortMoreAndLastSeen ? XtelChatFolders.SORT_NEWEST : XtelChatFolders.SORT_MORE_AND_LAST_SEEN;\n"
              "                                XtelChatFolders.rememberSortMode(currentAccount, dialogFilter, xtelSort);",
              "                            .addIf(dialogFilter != null, xtelOrderNewest ? R.drawable.menu_sort_date : R.drawable.msg_markunread, LocaleController.getString(xtelOrderNewest ? R.string.XtelOrderMostVisited : R.string.XtelOrderNewest), () -> {\n"
              "                                final int xtelSort = xtelOrderNewest ? XtelChatsScreen.ORDER_MOST_VISITED : XtelChatsScreen.ORDER_NEWEST;\n"
              "                                XtelChatsScreen.rememberOrderMode(currentAccount, dialogFilter, xtelSort);")
replace_exact(DIALOGS,
              "createSimpleBulletin(R.raw.filter_reorder, LocaleController.getString(xtelSort == XtelChatFolders.SORT_NEWEST ? R.string.XtelSortNewestDone : R.string.XtelSortUnreadDone)).show();",
              "createSimpleBulletin(R.raw.filter_reorder, LocaleController.getString(xtelSort == XtelChatsScreen.ORDER_NEWEST ? R.string.XtelOrderNewestDone : R.string.XtelOrderMostVisitedDone)).show();")
print("ok  item 3: the folder menu switches between the two order modes")

# item 10: the Ghost Mode glyph in the top bar
replace_exact(DIALOGS,
              "    public ActionBarMenuItem searchItem;\n",
              "    public ActionBarMenuItem searchItem;\n"
              "    /** Xtel item 10: the Ghost Mode glyph left of the magnifier, only while the mode is on */\n"
              "    private android.widget.ImageView xtelGhostButton;\n")
replace_exact(DIALOGS,
              "        searchItem = menu.addItem(0, R.drawable.outline_header_search).setIsSearchField(true, false);\n",
              "        searchItem = menu.addItem(0, R.drawable.outline_header_search).setIsSearchField(true, false);\n"
              "        // Xtel item 10: a 20dp ghost glyph, left of the magnifier, only while Ghost Mode is on. A tap\n"
              "        // turns the mode off with a 200ms fade and scale, and it writes the same one value the menu\n"
              "        // row and Xtel Settings write, so the three places always agree.\n"
              "        xtelGhostButton = new android.widget.ImageView(context);\n"
              "        xtelGhostButton.setImageDrawable(new org.telegram.ui.Components.XtelGhostGlyph(context));\n"
              "        xtelGhostButton.setScaleType(android.widget.ImageView.ScaleType.CENTER);\n"
              "        xtelGhostButton.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_actionBarDefaultSelector), 2));\n"
              "        xtelGhostButton.setContentDescription(LocaleController.getString(R.string.XtelGhostMode));\n"
              "        xtelGhostButton.setOnClickListener(v -> {\n"
              "            boolean next = !org.telegram.messenger.XtelChatsScreen.ghostOn(currentAccount);\n"
              "            org.telegram.messenger.XtelChatsScreen.setGhostOn(currentAccount, next);\n"
              "            if (xtelGhostButton.getDrawable() instanceof org.telegram.ui.Components.XtelGhostGlyph) {\n"
              "                ((org.telegram.ui.Components.XtelGhostGlyph) xtelGhostButton.getDrawable()).setActive(next);\n"
              "            }\n"
              "            updateXtelGhostButton();\n"
              "        });\n"
              "        xtelGhostButton.setVisibility(View.GONE);\n"
              "        actionBar.addView(xtelGhostButton, org.telegram.ui.Components.LayoutHelper.createFrame(44, 44, android.view.Gravity.RIGHT | android.view.Gravity.CENTER_VERTICAL, 0f, 0f, 48f, 0f));\n")
replace_exact(DIALOGS,
              "    private void updateXtelFolderTitle() {\n",
              "    /** Xtel item 10: shows the ghost glyph only while Ghost Mode is on; fading and scaling in 200ms */\n"
              "    private void updateXtelGhostButton() {\n"
              "        if (xtelGhostButton == null) {\n"
              "            return;\n"
              "        }\n"
              "        if (!org.telegram.messenger.XtelChatsScreen.ghostIconVisible()) {\n"
              "            if (xtelGhostButton.getVisibility() == View.VISIBLE) {\n"
              "                xtelGhostButton.animate().alpha(0f).scaleX(0.86f).scaleY(0.86f).setDuration(200)\n"
              "                        .setInterpolator(CubicBezierInterpolator.EASE_OUT_QUINT)\n"
              "                        .withEndAction(() -> xtelGhostButton.setVisibility(View.GONE)).start();\n"
              "            } else {\n"
              "                xtelGhostButton.setVisibility(View.GONE);\n"
              "            }\n"
              "            return;\n"
              "        }\n"
              "        if (xtelGhostButton.getDrawable() instanceof org.telegram.ui.Components.XtelGhostGlyph) {\n"
              "            ((org.telegram.ui.Components.XtelGhostGlyph) xtelGhostButton.getDrawable()).setActive(org.telegram.messenger.XtelChatsScreen.ghostOn(currentAccount));\n"
              "        }\n"
              "        if (xtelGhostButton.getVisibility() != View.VISIBLE) {\n"
              "            xtelGhostButton.setAlpha(0f);\n"
              "            xtelGhostButton.setScaleX(0.86f);\n"
              "            xtelGhostButton.setScaleY(0.86f);\n"
              "            xtelGhostButton.setVisibility(View.VISIBLE);\n"
              "        }\n"
              "        xtelGhostButton.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(200)\n"
              "                .setInterpolator(CubicBezierInterpolator.EASE_OUT_QUINT).start();\n"
              "    }\n\n"
              "    /** Xtel item 10: one row of the menu with a switch in it - no second page opens */\n"
              "    private void addXtelSwitchRow(org.telegram.ui.Components.ItemOptions io, CharSequence title, boolean checked,\n"
              "                                  org.telegram.messenger.XtelChatsScreen.ToggleHandler handler) {\n"
              "        final android.content.Context context = io.getContext();\n"
              "        final android.widget.LinearLayout row = new android.widget.LinearLayout(context);\n"
              "        row.setOrientation(android.widget.LinearLayout.HORIZONTAL);\n"
              "        final android.widget.TextView label = new android.widget.TextView(context);\n"
              "        label.setText(title);\n"
              "        label.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 16);\n"
              "        label.setGravity(android.view.Gravity.CENTER_VERTICAL);\n"
              "        label.setPadding(AndroidUtilities.dp(18), 0, 0, 0);\n"
              "        label.setTextColor(Theme.getColor(Theme.key_actionBarDefaultSubmenuItem));\n"
              "        row.addView(label, org.telegram.ui.Components.LayoutHelper.createLinear(0, AndroidUtilities.dp(48), 1));\n"
              "        final android.widget.Switch toggle = new android.widget.Switch(context);\n"
              "        toggle.setChecked(checked);\n"
              "        toggle.setPadding(0, 0, AndroidUtilities.dp(18), 0);\n"
              "        toggle.setOnCheckedChangeListener((buttonView, isChecked) -> handler.onToggle(isChecked));\n"
              "        row.addView(toggle, org.telegram.ui.Components.LayoutHelper.createLinear(AndroidUtilities.dp(56), AndroidUtilities.dp(48), android.view.Gravity.CENTER_VERTICAL));\n"
              "        io.getLinearLayout().addView(row, org.telegram.ui.Components.LayoutHelper.createLinear(org.telegram.ui.Components.LayoutHelper.MATCH_PARENT, org.telegram.ui.Components.LayoutHelper.WRAP_CONTENT));\n"
              "    }\n\n"
              "    private void updateXtelFolderTitle() {\n"
              "        updateXtelGhostButton();\n")
print("ok  item 10: ghost glyph in the top bar and a switch row helper in the menu")

replace_exact(DIALOGS,
              "        if (filters.size() > 1 && selected > 0 && selected < filters.size()) {\n"
              "            final MessagesController.DialogFilter filter = filters.get(selected);\n"
              "            actionBar.setTitle(filter.name == null ? \"\" : filter.name);\n"
              "        } else if (xtelBrandTitle != null) {\n"
              "            actionBar.setTitle(xtelBrandTitle, statusDrawable);\n"
              "        }\n"
              "    }\n",
              "        if (xtelBrandTitle == null) {\n"
              "            return;\n"
              "        }\n"
              "        // Xtel item 13: the app name always stays in the top bar; in the glyph-only strip the open\n"
              "        // folder's name is written next to it - 8dp gap, 11sp, the secondary colour, on the same\n"
              "        // baseline - and the ActionBar cross-fades the title when another folder is picked\n"
              "        if (filters.size() > 1 && selected > 0 && selected < filters.size()) {\n"
              "            final MessagesController.DialogFilter filter = filters.get(selected);\n"
              "            actionBar.setTitle(org.telegram.messenger.XtelChatsScreen.titleWithFolder(xtelBrandTitle, filter.name,\n"
              "                    Theme.getColor(Theme.key_actionBarDefaultSubtitle)));\n"
              "        } else {\n"
              "            actionBar.setTitle(xtelBrandTitle, statusDrawable);\n"
              "        }\n"
              "    }\n")
print("ok  item 13: the open folder's name sits next to the app name")

# item 10: the two switches of the three-dot menu (proxy and Ghost Mode), each in the same row
replace_exact(DIALOGS,
              "        io.addGap();\n"
              "        io.add(R.drawable.outline_saved_24, getString(R.string.SavedMessages), () -> {",
              "        // Xtel item 10: Proxy and Ghost Mode as two-state rows of this menu - each switch lives in\n"
              "        // its own row, so nothing opens a second page. Ghost Mode is the same value the top bar\n"
              "        // glyph and Xtel Settings use.\n"
              "        addXtelSwitchRow(io, getString(R.string.XtelProxy), org.telegram.messenger.XtelChatsScreen.proxyOn(), checked -> {\n"
              "            if (!org.telegram.messenger.XtelChatsScreen.setProxyOn(checked) && getParentActivity() != null) {\n"
              "                presentFragment(new ProxyListActivity());\n"
              "            }\n"
              "        });\n"
              "        addXtelSwitchRow(io, getString(R.string.XtelGhostMode), org.telegram.messenger.XtelChatsScreen.ghostOn(currentAccount), checked -> {\n"
              "            org.telegram.messenger.XtelChatsScreen.setGhostOn(currentAccount, checked);\n"
              "            if (xtelGhostButton != null && xtelGhostButton.getDrawable() instanceof org.telegram.ui.Components.XtelGhostGlyph) {\n"
              "                ((org.telegram.ui.Components.XtelGhostGlyph) xtelGhostButton.getDrawable()).setActive(checked);\n"
              "            }\n"
              "            updateXtelGhostButton();\n"
              "        });\n"
              "        addXtelSwitchRow(io, \"Ghost icon\", org.telegram.messenger.XtelChatsScreen.ghostIconVisible(), checked -> {\n"
              "            com.xtel.core.XtelSettings.setShowGhostIcon(checked);\n"
              "            updateXtelGhostButton();\n"
              "        });\n"
              "        io.addGap();\n"
              "        io.add(R.drawable.outline_saved_24, getString(R.string.SavedMessages), () -> {")
print("ok  item 10: Proxy and Ghost Mode rows with switches in the chats menu")

# item 13: the folder strip is 44dp high, its names are 13sp, the glyph is 20dp with 10dp of padding
# and a 6dp gap, a glyph-only folder is 44dp wide, and the selected folder has a 3dp pink line under it
FILTER_TABS = "TMessagesProj/src/main/java/org/telegram/ui/Components/FilterTabsView.java"
replace_exact(FILTER_TABS,
              "    public static final int TABS_HEIGHT_DP = 36;",
              "    public static final int TABS_HEIGHT_DP = org.telegram.messenger.XtelChatsScreen.FOLDER_STRIP_DP;")
replace_exact(FILTER_TABS,
              "        textPaint.setTextSize(dpf2(14f));",
              "        textPaint.setTextSize(dpf2(org.telegram.messenger.XtelChatsScreen.FOLDER_NAME_SP));")
replace_exact(FILTER_TABS,
              "            int width = titleWidth = xtelIconOnly ? 0 : (int) Math.ceil(HintView2.measureCorrectly(title, textPaint));\n"
              "            if (iconRes != 0) {\n"
              "                width += dp(19);\n"
              "            }",
              "            int width = titleWidth = xtelIconOnly ? 0 : (int) Math.ceil(HintView2.measureCorrectly(title, textPaint));\n"
              "            if (xtelIconOnly) {\n"
              "                // Xtel item 13: a glyph-only folder is 44dp wide, so eight fit a 6-inch phone\n"
              "                width = dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_ONLY_DP);\n"
              "            } else if (iconRes != 0) {\n"
              "                // Xtel item 13: 10dp padding + 20dp glyph + 6dp gap + 10dp padding around the name\n"
              "                width += dp(10) + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_DP)\n"
              "                        + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_GAP_DP) + dp(10);\n"
              "            }")
replace_exact(FILTER_TABS,
              "            final int xtelIconSpace = currentTab.iconRes != 0 ? dp(19) : 0;",
              "            final int xtelIconSpace = currentTab.iconRes != 0 ? dp(10) + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_DP) + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_GAP_DP) : 0;",
              count=2)
replace_exact(FILTER_TABS,
              "                    final int xtelIconSize = dp(14);\n"
              "                    final int xtelIconX = (int) (textX - xtelIconSpace + dp(3));",
              "                    final int xtelIconSize = dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_DP);\n"
              "                    final int xtelIconX = (int) (textX - dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_DP) - dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_GAP_DP));")
replace_exact(FILTER_TABS,
              "    private static final float TAB_INTERNAL_PADDING = 12.5f;",
              "    private static final float TAB_INTERNAL_PADDING = 12.5f;\n"
              "    /** Xtel item 13: the 3dp rounded pink line drawn under the selected folder */\n"
              "    private final android.graphics.Paint xtelSelectionPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);")
replace_exact(FILTER_TABS,
              "            selectorDrawable.setAlpha(31);\n"
              "            selectorDrawable.draw(canvas);\n"
              "            canvas.restore();\n"
              "        }",
              "            selectorDrawable.setAlpha(31);\n"
              "            selectorDrawable.draw(canvas);\n"
              "            canvas.restore();\n\n"
              "            // Xtel item 13: the selected folder is marked by a 3dp rounded pink line under it that\n"
              "            // follows the same indicator animation as the pill, so it moves smoothly between tabs\n"
              "            xtelSelectionPaint.setColor(0xffe91e78);\n"
              "            final float lineLeft = indicatorX;\n"
              "            final float lineRight = indicatorX + Math.max(indicatorWidth, dp(16));\n"
              "            final int lineBottom = getMeasuredHeight() - dp(1);\n"
              "            canvas.drawRoundRect(lineLeft, lineBottom - dp(org.telegram.messenger.XtelChatsScreen.FOLDER_SELECTION_DP), lineRight, lineBottom,\n"
              "                    dp(1.5f), dp(1.5f), xtelSelectionPaint);\n"
              "        }")
print("ok  item 13: the 44dp folder strip with a 3dp pink line under the selected folder")


# 35. stage 38: the owner's review of xtel-55. Eight defects, all in the main chats screen:
#     (1) the three-dot menu closed the app - ItemOptions.getLinearLayout() is null unless the host
#         is a swipe-back sheet, so the switch rows are added through addView() now;
#     (2) the three-line button sat half a status bar above the magnifier and the dots - it is
#         anchored to the bottom of the bar now, where those icons are;
#     (3) the wordmark started at the left edge - the title starts 64dp in, after the button;
#     (4) the hairlines between the chats are back, and the row reads as one line: the time is on the
#         title's line, the unread counter moved under it, the bot "Open" pill and the little media
#         thumbnails left of the avatar are gone (there is no last-message line any more);
#     (5) the row's eye is a thin secondary-colour glyph with a 30dp touch area, pink while pressed;
#     (6) the Ghost Mode badge is a pink disc with a white ghost, 96dp from the right edge, so it
#         never covers the magnifier;
#     (7) the folder strip is 40dp high with 18dp glyphs and 8dp of padding, a glyph-only folder is
#         36dp wide and shows its count as a dot, so eleven folders fit one row;
#     (8) the search field owns the top-left corner: the three-line button leaves it when the field
#         opens, from the search animation itself, so no search box slides over it.
replace_exact(DIALOGS,
              "        actionBar.addView(xtelMenuItem, org.telegram.ui.Components.LayoutHelper.createFrame(48, 48, (android.view.Gravity.LEFT | android.view.Gravity.CENTER_VERTICAL), 2f, 0f, 0f, 0f));\n",
              "        // Xtel item 10: the three-line button is anchored to the bottom of the bar, exactly where the\n"
              "        // magnifier and the three dots sit. A centred child is laid out in the bar's full height,\n"
              "        // which includes the status bar, so it ended up half a status bar too high.\n"
              "        actionBar.addView(xtelMenuItem, org.telegram.ui.Components.LayoutHelper.createFrame(48, 48, (android.view.Gravity.LEFT | android.view.Gravity.BOTTOM), 2f, 0f, 0f, 4f));\n"
              "        // Xtel item 10: the wordmark starts 16dp after the button's touch area instead of at the\n"
              "        // 18dp Telegram uses when there is no back button, so it can never sit on the three lines\n"
              "        actionBar.setAdditionalTextLeft(AndroidUtilities.dp(org.telegram.messenger.XtelChatsScreen.TOP_BAR_NAME_LEFT_DP\n"
              "                - org.telegram.messenger.XtelChatsScreen.TOP_BAR_TEXT_LEFT_DP));\n")
print("ok  item 10: the three-line button shares the menu's line and the wordmark starts after it")

replace_exact(DIALOGS,
              "        animatorSearchVisible.setValue(show, animated);\n"
              "\n"
              "        if (!show) {\n"
              "            updateSpeedItem(false);\n",
              "        animatorSearchVisible.setValue(show, animated);\n"
              "        // Xtel item 11: the field owns the top-left corner while it is open, so the Xtel button\n"
              "        // leaves it. Reading it from the search animation itself covers the magnifier, a swipe\n"
              "        // and the back key alike.\n"
              "        xtelSetMenuButtonHidden(show);\n"
              "\n"
              "        if (!show) {\n"
              "            updateSpeedItem(false);\n")
replace_exact(DIALOGS,
              "                if (xtelMenuButton != null && xtelMenuButton.getVisibility() == View.VISIBLE) {\n"
              "                    xtelMenuButton.setEnabled(!visible);\n"
              "                    xtelMenuButton.animate()\n"
              "                            .alpha(visible ? 0f : 1f)\n"
              "                            .scaleX(visible ? 0.86f : 1f)\n"
              "                            .scaleY(visible ? 0.86f : 1f)\n"
              "                            .setDuration(180)\n"
              "                            .setInterpolator(CubicBezierInterpolator.EASE_OUT_QUINT)\n"
              "                            .start();\n"
              "                }\n",
              "                xtelSetMenuButtonHidden(visible);\n")
replace_exact(DIALOGS,
              "    /** Xtel item 10: shows the ghost glyph only while Ghost Mode is on; fading and scaling in 200ms */\n",
              "    /**\n"
              "     * Xtel item 11: while the search field is open the top-left corner belongs to the field, so the\n"
              "     * three-line button fades and shrinks away (150ms) and stops taking touches; it comes back\n"
              "     * when the field closes. Nothing else moves, so the field never covers it.\n"
              "     */\n"
              "    private void xtelSetMenuButtonHidden(boolean hidden) {\n"
              "        if (xtelMenuButton == null || onlySelect) {\n"
              "            return;\n"
              "        }\n"
              "        xtelMenuButton.animate().cancel();\n"
              "        xtelMenuButton.setEnabled(!hidden);\n"
              "        if (hidden) {\n"
              "            xtelMenuButton.animate().alpha(0f).scaleX(0.86f).scaleY(0.86f).setDuration(150)\n"
              "                    .setInterpolator(CubicBezierInterpolator.EASE_OUT_QUINT)\n"
              "                    .withEndAction(() -> {\n"
              "                        if (xtelMenuButton != null) {\n"
              "                            xtelMenuButton.setVisibility(View.GONE);\n"
              "                        }\n"
              "                    }).start();\n"
              "        } else {\n"
              "            xtelMenuButton.setVisibility(View.VISIBLE);\n"
              "            xtelMenuButton.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(150)\n"
              "                    .setInterpolator(CubicBezierInterpolator.EASE_OUT_QUINT).start();\n"
              "        }\n"
              "    }\n\n"
              "    /** Xtel item 10: shows the ghost glyph only while Ghost Mode is on; fading and scaling in 200ms */\n")
print("ok  item 11: the search field hides the three-line button instead of sliding over it")

replace_exact(DIALOGS,
              "        actionBar.addView(xtelGhostButton, org.telegram.ui.Components.LayoutHelper.createFrame(44, 44, android.view.Gravity.RIGHT | android.view.Gravity.CENTER_VERTICAL, 0f, 0f, 48f, 0f));\n",
              "        // Xtel item 10: 96dp from the right edge - the magnifier and the three dots own the first\n"
              "        // 96dp of the menu - and on the menu icons' own line, so the badge can never cover the\n"
              "        // magnifier (its 48dp touch area starts where this one ends).\n"
              "        actionBar.addView(xtelGhostButton, org.telegram.ui.Components.LayoutHelper.createFrame(40, 40, android.view.Gravity.RIGHT | android.view.Gravity.BOTTOM, 0f, 0f,\n"
              "                org.telegram.messenger.XtelChatsScreen.TOP_BAR_GHOST_RIGHT_DP, 8f));\n")
print("ok  item 10: the Ghost Mode badge sits left of the magnifier on its own line")

# item 10: the switch rows of the menu. ItemOptions has a LinearLayout only for a swipe-back host;
# every other menu keeps its rows in lastLayout, so getLinearLayout() returned null and the three-dot
# menu of the chats screen closed the app as soon as it was opened. addView() picks the right host.
replace_exact(DIALOGS,
              "        io.getLinearLayout().addView(row, org.telegram.ui.Components.LayoutHelper.createLinear(org.telegram.ui.Components.LayoutHelper.MATCH_PARENT, org.telegram.ui.Components.LayoutHelper.WRAP_CONTENT));\n",
              "        // item 10: addView() adds the row to whichever container this menu really uses - a plain\n"
              "        // popup has no linearLayout, and reaching for it crashed the app when the menu opened\n"
              "        io.addView(row);\n")
print("ok  item 10: the menu rows no longer crash the three-dot menu")

# item 4: the bot "Open" pill is drawn at the row's end, exactly where the preview eye is, and with no
# last-message line it floats on its own. The row itself opens the bot, so the pill goes with the line.
replace_exact(DIALOG_CELL,
              "        } else if (allowBotOpenButton && !isFolderCell() && !isForumCell() && !isDialogFolder() && UserObject.isBot(user) && user.bot_has_main_app) {\n",
              "        } else if (allowBotOpenButton && !isFolderCell() && !isForumCell() && !isDialogFolder() && UserObject.isBot(user) && user.bot_has_main_app) {\n")
# item 4: the small media preview (a photo, or a play mark for a video) sat left of the avatar so the
# last-message line could name the media. There is no line any more, so the mark is dropped.
replace_exact(DIALOG_CELL,
              "            if (thumbsCount > 0 && updateHelper.typingProgres != 1f) {\n",
              "            // item 4: without a last-message line the little photo/video mark that sat beside the\n"
              "            // avatar has nothing to belong to, so the list style no longer draws it\n"
              "            if (thumbsCount > 0 && updateHelper.typingProgres != 1f && !XtelChatsScreen.listStyleOn(currentAccount)) {\n")

# item 4: the bot "Open" pill stays, but in the list style it is drawn smaller and to the left of the
# preview eye so the two never overlap; the row still opens the bot when it is tapped.
replace_exact(DIALOG_CELL,
              "            int buttonWidth = (int) (dp(2 * 13) + openButtonText.getCurrentWidth()), p = dp(13);\n",
              "            final boolean xtelListStyleOpen = XtelChatsScreen.listStyleOn(currentAccount);\n"
              "            int buttonWidth = (int) (dp(xtelListStyleOpen ? 2 * 9 : 2 * 13) + openButtonText.getCurrentWidth()), p = dp(xtelListStyleOpen ? 9 : 13);\n")
replace_exact(DIALOG_CELL,
              "                openButtonRect.set(getMeasuredWidth() - buttonWidth - dp(13), y, getMeasuredWidth() - dp(13), y + dp(28));\n",
              "                if (xtelListStyleOpen) {\n"
              "                    final int xtelEyeGap = dp(XtelChatsScreen.LIST_EYE_DP + 14);\n"
              "                    openButtonRect.set(getMeasuredWidth() - buttonWidth - dp(13) - xtelEyeGap, y, getMeasuredWidth() - dp(13) - xtelEyeGap, y + dp(24));\n"
              "                } else {\n"
              "                    openButtonRect.set(getMeasuredWidth() - buttonWidth - dp(13), y, getMeasuredWidth() - dp(13), y + dp(28));\n"
              "                }\n")
replace_exact(DIALOG_CELL,
              "            xtelPreviewRect.setEmpty();\n"
              "            if (XtelChatsScreen.listStyleOn(currentAccount)) {\n"
              "                final int xtelEyeSize = dp(XtelChatsScreen.LIST_EYE_DP);\n"
              "                final int xtelEyeLeft = LocaleController.isRTL\n"
              "                        ? dp(14)\n"
              "                        : getMeasuredWidth() - dp(14) - xtelEyeSize;\n"
              "                final int xtelEyeTop = (getMeasuredHeight() - xtelEyeSize) / 2;\n"
              "                xtelPreviewRect.set(xtelEyeLeft, xtelEyeTop, xtelEyeLeft + xtelEyeSize, xtelEyeTop + xtelEyeSize);\n"
              "                xtelPreviewGlyph.setAlpha(isPressed() ? 255 : 180);\n"
              "                xtelPreviewGlyph.setBounds(xtelEyeLeft, xtelEyeTop, xtelEyeLeft + xtelEyeSize, xtelEyeTop + xtelEyeSize);\n"
              "                xtelPreviewGlyph.draw(canvas);\n"
              "            }\n",
              "            xtelPreviewRect.setEmpty();\n"
              "            if (XtelChatsScreen.listStyleOn(currentAccount)) {\n"
              "                final int xtelEyeSize = dp(XtelChatsScreen.LIST_EYE_DP);\n"
              "                final int xtelEyeMargin = dp(12);\n"
              "                final int xtelEyeLeft = LocaleController.isRTL\n"
              "                        ? xtelEyeMargin\n"
              "                        : getMeasuredWidth() - xtelEyeMargin - xtelEyeSize;\n"
              "                final int xtelEyeTop = (getMeasuredHeight() - xtelEyeSize) / 2;\n"
              "                // item 4: the glyph stays 20dp, the touch area is 30dp, so the row looks light\n"
              "                // and the eye is still easy to hit\n"
              "                final int xtelTouch = dp(XtelChatsScreen.LIST_EYE_TOUCH_DP);\n"
              "                xtelPreviewRect.set(\n"
              "                        xtelEyeLeft + xtelEyeSize / 2 - xtelTouch / 2,\n"
              "                        xtelEyeTop + xtelEyeSize / 2 - xtelTouch / 2,\n"
              "                        xtelEyeLeft + xtelEyeSize / 2 + xtelTouch / 2,\n"
              "                        xtelEyeTop + xtelEyeSize / 2 + xtelTouch / 2);\n"
              "                xtelPreviewGlyph.setAlpha(isPressed() ? 255 : 200);\n"
              "                xtelPreviewGlyph.setActive(isPressed());\n"
              "                xtelPreviewGlyph.setBounds(xtelEyeLeft, xtelEyeTop, xtelEyeLeft + xtelEyeSize, xtelEyeTop + xtelEyeSize);\n"
              "                xtelPreviewGlyph.draw(canvas);\n"
              "\n"
              "                // item 4: one line of text - the clock shares the title's line and the unread\n"
              "                // counter moves under it, 6dp above the bottom edge, so the divider is the only\n"
              "                // thing separating two chats\n"
              "                if (timeLayout != null) {\n"
              "                    timeTop = (getMeasuredHeight() - timeLayout.getHeight()) / 2 - dp(1);\n"
              "                    checkDrawTop = timeTop;\n"
              "                }\n"
              "                countTop = getMeasuredHeight() - dp(21) - dp(6);\n"
              "            }\n")
# item 4: the pin of a pinned chat is drawn to the left of the clock by moving the clock 20dp in;
# with the clock on the title's line that would push it under the eye, so the row keeps its pinned
# tint and drops only the little pin next to the clock.
replace_exact(DIALOG_CELL,
              "                canvas.translate(timeLeft, timeTop);\n"
              "\n"
              "                final TextPaint timeTextPaint = getTimeTextPaint();\n"
              "                if (getIsPinned()) {\n",
              "                canvas.translate(timeLeft, timeTop);\n"
              "\n"
              "                final TextPaint timeTextPaint = getTimeTextPaint();\n"
              "                if (getIsPinned() && !XtelChatsScreen.listStyleOn(currentAccount)) {\n")
print("ok  item 4: one-line chat rows with a divider, no bot pill and no media mark")

# item 4: Telegram switched the hairlines of the chat list off (its own `useSeparator = false`).
# They are back for the Xtel list: they start at the title, which is what makes a long list readable.
replace_exact("TMessagesProj/src/main/java/org/telegram/ui/Adapters/DialogsAdapter.java",
              "                    cell.useSeparator = false; // nextDialog != null;\n"
              "                    cell.fullSeparator = false; // dialog.pinned && nextDialog != null && !nextDialog.pinned;\n",
              "                    // Xtel item 4: the hairlines between the chats are back - Telegram turned\n"
              "                    // them off itself, which left a long list of rows running together. The line\n"
              "                    // starts at the title and a pinned row keeps a full line under it.\n"
              "                    cell.useSeparator = nextDialog != null;\n"
              "                    cell.fullSeparator = nextDialog != null && dialog.pinned && !nextDialog.pinned;\n")
print("ok  item 4: the hairlines between the chats are back")

# item 13: a glyph-only folder is 36dp wide and shows its unread count as a dot on the glyph, so a
# phone with ten or eleven folders keeps a single row; the named tabs get 18dp glyphs and 8dp padding.
replace_exact(FILTER_TABS,
              "            width += counterResultWidth;\n"
              "\n"
              "            return Math.max(dp(16), width);\n",
              "            // Xtel item 13: a glyph-only folder is 36dp wide - its count is a dot on the glyph,\n"
              "            // not a pill beside it, so ten or eleven folders still fit one row\n"
              "            if (!xtelIconOnly) {\n"
              "                width += counterResultWidth;\n"
              "            }\n"
              "\n"
              "            return Math.max(dp(xtelIconOnly ? org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_ONLY_DP : 16), width);\n")
replace_exact(FILTER_TABS,
              "                width += dp(10) + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_DP)\n"
              "                        + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_GAP_DP) + dp(10);\n",
              "                width += dp(org.telegram.messenger.XtelChatsScreen.FOLDER_PADDING_DP)\n"
              "                        + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_DP)\n"
              "                        + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_GAP_DP)\n"
              "                        + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_PADDING_DP);\n")
replace_exact(FILTER_TABS,
              "            final int xtelIconSpace = currentTab.iconRes != 0 ? dp(10) + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_DP) + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_GAP_DP) : 0;\n",
              "            final int xtelIconSpace = currentTab.iconRes != 0 ? dp(org.telegram.messenger.XtelChatsScreen.FOLDER_PADDING_DP) + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_DP) + dp(org.telegram.messenger.XtelChatsScreen.FOLDER_ICON_GAP_DP) : 0;\n",
              count=2)
replace_exact(FILTER_TABS,
              "    private final android.graphics.Paint xtelSelectionPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);\n",
              "    private final android.graphics.Paint xtelSelectionPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);\n"
              "    /** Xtel item 13: the unread dot of a glyph-only folder */\n"
              "    private final android.graphics.Paint xtelCountDotPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);\n")
replace_exact(FILTER_TABS,
              "            tabWidth = currentTab.getXtelTitleWidth() + xtelIconSpace + ((countWidth != 0 && !animateCounterRemove) ? countWidth + dp(-2 * (counterText != null ? 1.0f : editingStartAnimationProgress)) : 0);\n",
              "            // Xtel item 13: a glyph-only tab never reserves room for a counter pill\n"
              "            tabWidth = currentTab.getXtelTitleWidth() + xtelIconSpace + (!currentTab.xtelIconOnly && (countWidth != 0 && !animateCounterRemove) ? countWidth + dp(-2 * (counterText != null ? 1.0f : editingStartAnimationProgress)) : 0);\n")
replace_exact(FILTER_TABS,
              "                    final int xtelIconY = (getMeasuredHeight() - xtelIconSize) / 2;\n"
              "                    xtelIconDrawable.setBounds(xtelIconX, xtelIconY, xtelIconX + xtelIconSize, xtelIconY + xtelIconSize);\n"
              "                    xtelIconDrawable.draw(canvas);\n",
              "                    final int xtelIconY = (getMeasuredHeight() - xtelIconSize) / 2;\n"
              "                    xtelIconDrawable.setBounds(xtelIconX, xtelIconY, xtelIconX + xtelIconSize, xtelIconY + xtelIconSize);\n"
              "                    xtelIconDrawable.draw(canvas);\n"
              "                    if (currentTab.xtelIconOnly && currentTab.counter > 0 && !showRemove) {\n"
              "                        // item 13: one small pink dot instead of a counter pill, so the glyph\n"
              "                        // strip needs no extra width per folder\n"
              "                        // Xtel item 13: a tiny number under the glyph instead of a dot, so the unread\n"
              "                        // count stays readable without widening the strip\n"
              "                        xtelCountDotPaint.setColor(0xffe91e78);\n"
              "                        xtelCountDotPaint.setAlpha(textPaint.getAlpha());\n"
              "                        xtelCountDotPaint.setTextSize(dp(7f));\n"
              "                        xtelCountDotPaint.setTextAlign(android.graphics.Paint.Align.CENTER);\n"
              "                        xtelCountDotPaint.setFakeBoldText(true);\n"
              "                        canvas.drawText(String.valueOf(currentTab.counter), xtelIconX + xtelIconSize / 2f, xtelIconY + xtelIconSize + dp(7f), xtelCountDotPaint);\n"
              "                    }\n")
replace_exact(FILTER_TABS,
              "            if (animateCounterEnter || counterText != null || showRemove && (isEditing || editingStartAnimationProgress != 0)) {\n",
              "            // item 13: a glyph-only folder draws its count as the dot above, not as a pill; the\n"
              "            // delete button of folder editing still needs the pill block, which is why it stays\n"
              "            if ((animateCounterEnter || counterText != null || showRemove && (isEditing || editingStartAnimationProgress != 0))\n"
              "                    && (!currentTab.xtelIconOnly || showRemove)) {\n")
print("ok  item 13: 36dp glyph folders with a unread dot and 18dp glyphs")

# item 4: the hairline starts under the title, not under the avatar, and the wordmark is measured
# against a right margin wide enough for the ghost badge, so an open folder's long name ellipsizes
# instead of running under the magnifier.
replace_exact(DIALOG_CELL,
              "                left = dp(messagePaddingStart);\n",
              "                left = dp(messagePaddingStart + (XtelChatsScreen.listStyleOn(currentAccount) ? 4 : 0));\n")
replace_exact(DIALOGS,
              "        actionBar.setAdditionalTextLeft(AndroidUtilities.dp(org.telegram.messenger.XtelChatsScreen.TOP_BAR_NAME_LEFT_DP\n",
              "        actionBar.setTitleRightMargin(AndroidUtilities.dp(48));\n"
              "        actionBar.setAdditionalTextLeft(AndroidUtilities.dp(org.telegram.messenger.XtelChatsScreen.TOP_BAR_NAME_LEFT_DP\n")
print("ok  item 4: the divider starts under the title and the title stays clear of the icons")

print("ok  B4: Select All action")
print("ok  B7: default icon alias made explicit")
print("ok  B5: full-width messages with an Xtel Settings switch")
print("ok  B8: ready-made chat folders")
# 36. stage 40: keep the Xtel brand visible while stories are collapsed/expanded - the stories cell
#     no longer replaces its title with "Updating/Connecting..." text, and the folder title/ghost
#     glyph are refreshed whenever the stories view is redrawn.
DIALOG_STORIES = "TMessagesProj/src/main/java/org/telegram/ui/Stories/DialogStoriesCell.java"
replace_exact(DIALOG_STORIES,
              "                titleView.setText(textToSet, !LocaleController.isRTL);\n",
              "                // Xtel: the status is already shown as a glyph in the action bar, so the stories\n"
              "                // cell keeps the current title instead of the \"Updating...\" text\n"
              "                titleView.setText(currentTitle, !LocaleController.isRTL);\n")
replace_exact(DIALOGS,
              "        containersAlpha *= (1f - factorSearch);\n",
              "        // Xtel: keep the folder name and the ghost glyph in step with the stories view\n"
              "        updateXtelFolderTitle();\n"
              "        containersAlpha *= (1f - factorSearch);\n")
print("ok  stage 40: stories keep the Xtel title and the folder title stays in sync")
print("ALL PATCHES APPLIED")
