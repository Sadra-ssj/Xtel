#!/usr/bin/env python3
"""Xtel apply_patches bootstrap.

The full historical script was accidentally truncated. This loader fetches the last known-good
copy from commit 624d954, applies the stage-41b overflow-menu fix in-memory, writes a temporary
assembled script, and executes it with the original argv.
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
    out = pathlib.Path(__file__).resolve().parent / "_apply_patches_assembled.py"
    out.write_text(text, encoding="utf-8")
    sys.argv[0] = str(out)
    runpy.run_path(str(out), run_name="__main__")

if __name__ == "__main__":
    main()
