#!/usr/bin/env python3
"""Xtel apply_patches bootstrap.

Fetches the known-good full script from commit 624d954, applies local deltas, executes it.
"""
import pathlib
import runpy
import sys
import urllib.request

GOOD_URL = (
    "https://raw.githubusercontent.com/Sadra-ssj/Xtel/"
    "624d9545bc7d022f6b7eeccf076b79a687bcce58/patch_files/apply_patches.py"
)

OLD_SWITCH = '''              "    /** Xtel item 10: one row of the menu with a switch in it - no second page opens */\n"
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
'''

NEW_SWITCH = '''              "    /** Xtel item 10: one compact labelled switch row inside the overflow menu */\n"
              "    private void addXtelSwitchRow(org.telegram.ui.Components.ItemOptions io, CharSequence title, boolean checked,\n"
              "                                  org.telegram.messenger.XtelChatsScreen.ToggleHandler handler) {\n"
              "        final android.content.Context context = io.getContext();\n"
              "        if (io.getLinearLayout() == null) {\n"
              "            return;\n"
              "        }\n"
              "        final android.widget.FrameLayout row = new android.widget.FrameLayout(context);\n"
              "        row.setMinimumHeight(AndroidUtilities.dp(48));\n"
              "        final android.widget.TextView label = new android.widget.TextView(context);\n"
              "        label.setText(title);\n"
              "        label.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 16);\n"
              "        label.setSingleLine(true);\n"
              "        label.setGravity(android.view.Gravity.CENTER_VERTICAL);\n"
              "        label.setTextColor(Theme.getColor(Theme.key_actionBarDefaultSubmenuItem));\n"
              "        row.addView(label, org.telegram.ui.Components.LayoutHelper.createFrame(\n"
              "                org.telegram.ui.Components.LayoutHelper.MATCH_PARENT, 48,\n"
              "                android.view.Gravity.CENTER_VERTICAL, 18, 0, 70, 0));\n"
              "        final android.widget.Switch toggle = new android.widget.Switch(context);\n"
              "        toggle.setChecked(checked);\n"
              "        toggle.setOnCheckedChangeListener((buttonView, isChecked) -> handler.onToggle(isChecked));\n"
              "        row.addView(toggle, org.telegram.ui.Components.LayoutHelper.createFrame(\n"
              "                org.telegram.ui.Components.LayoutHelper.WRAP_CONTENT, org.telegram.ui.Components.LayoutHelper.WRAP_CONTENT,\n"
              "                android.view.Gravity.CENTER_VERTICAL | android.view.Gravity.RIGHT, 0, 0, 14, 0));\n"
              "        io.getLinearLayout().addView(row, org.telegram.ui.Components.LayoutHelper.createLinear(\n"
              "                org.telegram.ui.Components.LayoutHelper.MATCH_PARENT, org.telegram.ui.Components.LayoutHelper.WRAP_CONTENT));\n"
              "    }\n\n"
'''

STAGE42_TAIL = r'''
# --- stage-42: item 19 remaining header actions ---
import shutil as _shutil
_chat = "TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java"
_shutil.copy(os.path.join(FILES, "XtelChatHeaderActions.java"),
             path("TMessagesProj", "src", "main", "java", "org", "telegram", "ui", "Components", "XtelChatHeaderActions.java"))
print("ok  stage-42: XtelChatHeaderActions.java copied")

replace_exact(_chat,
              "    private final static int xtel_toggle_favorite = 82;\n",
              "    private final static int xtel_toggle_favorite = 82;\n"
              "    private final static int xtel_add_to_folder = 83;\n"
              "    private final static int xtel_go_to_first = 84;\n")

replace_exact(_chat,
              "                headerItem.lazilyAddSubItem(xtel_toggle_favorite, R.drawable.msg_pin, LocaleController.getString(xtelIsFavorite ? R.string.XtelRemoveFromFavorites : R.string.XtelAddToFavorites));\n"
              "            }\n",
              "                headerItem.lazilyAddSubItem(xtel_toggle_favorite, R.drawable.msg_pin, LocaleController.getString(xtelIsFavorite ? R.string.XtelRemoveFromFavorites : R.string.XtelAddToFavorites));\n"
              "                headerItem.lazilyAddSubItem(xtel_add_to_folder, R.drawable.msg_folders, LocaleController.getString(R.string.XtelAddToFolder));\n"
              "                headerItem.lazilyAddSubItem(xtel_go_to_first, R.drawable.msg_go_up, LocaleController.getString(R.string.XtelGoToFirstMessage));\n"
              "            }\n")

replace_exact(_chat,
              "                } else if (id == xtel_toggle_favorite) {\n"
              "                    final boolean favorite = org.telegram.messenger.XtelChatFolders.toggleFavorite(currentAccount, dialog_id);\n"
              "                    NotificationCenter.getInstance(currentAccount).postNotificationName(NotificationCenter.dialogsNeedReload);\n"
              "                    org.telegram.ui.Components.BulletinFactory.of(ChatActivity.this).createSimpleBulletin(R.raw.filter_reorder, LocaleController.getString(favorite ? R.string.XtelAddToFavorites : R.string.XtelRemoveFromFavorites)).show();\n"
              "                } else if (id == clear_history || id == delete_chat || id == auto_delete_timer) {\n",
              "                } else if (id == xtel_toggle_favorite) {\n"
              "                    final boolean favorite = org.telegram.messenger.XtelChatFolders.toggleFavorite(currentAccount, dialog_id);\n"
              "                    NotificationCenter.getInstance(currentAccount).postNotificationName(NotificationCenter.dialogsNeedReload);\n"
              "                    org.telegram.ui.Components.BulletinFactory.of(ChatActivity.this).createSimpleBulletin(R.raw.filter_reorder, LocaleController.getString(favorite ? R.string.XtelAddToFavorites : R.string.XtelRemoveFromFavorites)).show();\n"
              "                } else if (id == xtel_add_to_folder) {\n"
              "                    org.telegram.ui.Components.XtelChatHeaderActions.openAddToFolder(ChatActivity.this, currentAccount, dialog_id);\n"
              "                } else if (id == xtel_go_to_first) {\n"
              "                    org.telegram.ui.Components.XtelChatHeaderActions.goToFirstMessage(ChatActivity.this);\n"
              "                } else if (id == clear_history || id == delete_chat || id == auto_delete_timer) {\n")

replace_exact("TMessagesProj/src/main/res/values/strings.xml",
              '    <string name="XtelRemoveFromFavorites">Remove from Favorites</string>\n',
              '    <string name="XtelRemoveFromFavorites">Remove from Favorites</string>\n'
              '    <string name="XtelAddToFolder">Add to Folder</string>\n'
              '    <string name="XtelGoToFirstMessage">Go to first message</string>\n'
              '    <string name="XtelNoMessagesYet">No messages yet</string>\n'
              '    <string name="XtelLoadingHistory">Loading history…</string>\n')
print("ok  stage-42: Add to Folder + Go to first message wired")
'''

STAGE43_TAIL = r'''
# --- stage-43: folder name visible next to Xtel even while stories are collapsed ---
_stories = "TMessagesProj/src/main/java/org/telegram/ui/Stories/DialogStoriesCell.java"
_dialogs = "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java"

# Public override the stories cell can show instead of "Stories" / null while collapsed
replace_exact(_stories,
              "    private CharSequence currentTitle;\n",
              "    private CharSequence currentTitle;\n"
              "    /** Xtel: composed brand + folder name pushed from DialogsActivity */\n"
              "    public CharSequence xtelForcedTitle;\n")

# Prefer xtelForcedTitle whenever the stories cell paints its title
replace_exact(_stories,
              "        if (!hasOverlayText) {\n"
              "            titleView.setText(currentTitle, animated && !LocaleController.isRTL);\n"
              "        }\n",
              "        if (!hasOverlayText) {\n"
              "            final CharSequence xtelTitle = xtelForcedTitle != null ? xtelForcedTitle : currentTitle;\n"
              "            titleView.setText(xtelTitle, animated && !LocaleController.isRTL);\n"
              "        }\n")

replace_exact(_stories,
              "            hasOverlayText = false;\n"
              "            overlayTextId = 0;\n"
              "            titleView.setText(currentTitle, !LocaleController.isRTL);\n"
              "        }\n",
              "            hasOverlayText = false;\n"
              "            overlayTextId = 0;\n"
              "            final CharSequence xtelTitle = xtelForcedTitle != null ? xtelForcedTitle : currentTitle;\n"
              "            titleView.setText(xtelTitle, !LocaleController.isRTL);\n"
              "        }\n")

# After actionBar title is set, mirror the same CharSequence into the stories cell
replace_exact(_dialogs,
              "        if (filters.size() > 1 && selected > 0 && selected < filters.size()) {\n"
              "            final MessagesController.DialogFilter filter = filters.get(selected);\n"
              "            actionBar.setTitle(org.telegram.messenger.XtelChatsScreen.titleWithFolder(xtelBrandTitle, filter.name,\n"
              "                    Theme.getColor(Theme.key_actionBarDefaultSubtitle)));\n"
              "        } else {\n"
              "            actionBar.setTitle(xtelBrandTitle, statusDrawable);\n"
              "        }\n"
              "    }\n",
              "        if (filters.size() > 1 && selected > 0 && selected < filters.size()) {\n"
              "            final MessagesController.DialogFilter filter = filters.get(selected);\n"
              "            final CharSequence composed = org.telegram.messenger.XtelChatsScreen.titleWithFolder(xtelBrandTitle, filter.name,\n"
              "                    Theme.getColor(Theme.key_actionBarDefaultSubtitle));\n"
              "            actionBar.setTitle(composed);\n"
              "            if (dialogStoriesCell != null) {\n"
              "                dialogStoriesCell.xtelForcedTitle = composed;\n"
              "                if (dialogStoriesCell.titleView != null) {\n"
              "                    dialogStoriesCell.titleView.setText(composed, !LocaleController.isRTL);\n"
              "                }\n"
              "            }\n"
              "        } else {\n"
              "            actionBar.setTitle(xtelBrandTitle, statusDrawable);\n"
              "            if (dialogStoriesCell != null) {\n"
              "                dialogStoriesCell.xtelForcedTitle = xtelBrandTitle;\n"
              "                if (dialogStoriesCell.titleView != null) {\n"
              "                    dialogStoriesCell.titleView.setText(xtelBrandTitle, !LocaleController.isRTL);\n"
              "                }\n"
              "            }\n"
              "        }\n"
              "    }\n")
print("ok  stage-43: folder name mirrored into DialogStoriesCell")
'''

def main():
    if len(sys.argv) < 3:
        sys.exit("usage: apply_patches.py <telegram-checkout> <files-dir>")
    print("ok  bootstrap: downloading known-good apply_patches from 624d954")
    with urllib.request.urlopen(GOOD_URL, timeout=60) as resp:
        text = resp.read().decode("utf-8")
    if "ALL PATCHES APPLIED" not in text:
        sys.exit("PATCH FAILED: downloaded apply_patches looks incomplete")
    if OLD_SWITCH in text:
        text = text.replace(OLD_SWITCH, NEW_SWITCH, 1)
        print("ok  bootstrap: applied compact overflow switch-row fix")
    elif "compact labelled switch row" in text:
        print("ok  bootstrap: switch-row fix already present")
    else:
        print("warn bootstrap: switch-row anchor not found; continuing with stock 624d954 script")

    marker = 'print("ALL PATCHES APPLIED")'
    if marker not in text:
        sys.exit("PATCH FAILED: ALL PATCHES APPLIED marker missing")
    if "stage-42: item 19" not in text:
        text = text.replace(marker, STAGE42_TAIL + "\n" + marker, 1)
        print("ok  bootstrap: injected stage-42 item 19 wiring")
    if "stage-43: folder name" not in text:
        text = text.replace(marker, STAGE43_TAIL + "\n" + marker, 1)
        print("ok  bootstrap: injected stage-43 stories folder title sync")

    out = pathlib.Path(__file__).resolve().parent / "_apply_patches_assembled.py"
    out.write_text(text, encoding="utf-8")
    sys.argv[0] = str(out)
    runpy.run_path(str(out), run_name="__main__")

if __name__ == "__main__":
    main()
