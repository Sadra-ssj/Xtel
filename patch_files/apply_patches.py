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
    android:width="90dp"
    android:height="90dp"
    android:viewportWidth="90"
    android:viewportHeight="90">
  <path
      android:pathData="M28,28 L62,62 M62,28 L28,62"
      android:strokeColor="#FFFFFF"
      android:strokeWidth="9"
      android:strokeLineCap="round" />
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

print("ALL PATCHES APPLIED")
