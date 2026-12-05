package com.xtel.core;

import android.content.Context;
import android.content.SharedPreferences;

import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.UserConfig;

/**
 * Xtel v2 setting state: one owner class, one storage file, one change event per value.
 *
 * <p>Every UI surface reads these methods and listens to the matching {@link XtelEvents} id, so no
 * surface can keep a stale value after another one changes it (v2 directive, section 7). Nothing
 * here touches the network or Telegram's own settings; a setting that Telegram already owns (for
 * example the proxy) is not duplicated.</p>
 */
public final class XtelSettings {

    /** the one storage file for every Xtel value */
    private static final String FILE = "xtel_settings";

    /* layout, per account and folder */
    public static final int LAYOUT_LIST = 0;
    public static final int LAYOUT_GRID = 1;

    /* sort, per account and folder (v2 C10 / C11) */
    public static final int SORT_MOST_VISITED = 0;
    public static final int SORT_NEWEST = 1;

    /* folder tab display, device wide (v2 C7) */
    public static final int TABS_NAMED = 0;
    public static final int TABS_ICON_ONLY = 1;

    /* launcher icon variants, device wide (v2 A1 / A2) */
    public static final int ICON_DEFAULT = 0;
    public static final int ICON_PURPLE = 1;
    public static final int ICON_BRONZE = 2;
    public static final int ICON_GOLD = 3;

    private XtelSettings() {
    }

    private static SharedPreferences prefs() {
        final Context context = ApplicationLoader.applicationContext;
        if (context == null) {
            // Never silently write to another process' prefs: the caller is running too early.
            throw new IllegalStateException("XtelSettings used before ApplicationLoader created its context");
        }
        return context.getSharedPreferences(FILE, Context.MODE_PRIVATE);
    }

    private static String accountKey(int account, String name) {
        return "a" + account + "_" + name;
    }

    private static String folderKey(int account, int folderId, String name) {
        return "a" + account + "_f" + folderId + "_" + name;
    }

    /* ------------------------------------------------------------------ *
     * ghost mode - per account (v2 D1 / D2)
     * ------------------------------------------------------------------ */

    /**
     * Ghost Mode, now owned by XtelSettings. The old key ("xtel_ghost_mode" in the account's main
     * settings, written by XtelChatFolders) is still read as a fallback so an install that already
     * had Ghost Mode on keeps its value after the migration; the first read migrates it into this
     * file. Writes go to both keys so a mixed build never disagrees.
     */
    public static boolean isGhost(int account) {
        final String key = accountKey(account, "ghost");
        final SharedPreferences p = prefs();
        if (p.contains(key)) {
            return p.getBoolean(key, false);
        }
        final boolean legacy = MessagesController.getMainSettings(account).getBoolean("xtel_ghost_mode", false);
        p.edit().putBoolean(key, legacy).apply();
        return legacy;
    }

    public static void setGhost(int account, boolean value) {
        if (isGhost(account) == value) {
            return; // idempotent: no event storm when a surface re-applies its own value
        }
        prefs().edit().putBoolean(accountKey(account, "ghost"), value).apply();
        MessagesController.getMainSettings(account).edit().putBoolean("xtel_ghost_mode", value).apply();
        XtelEvents.post(XtelEvents.GHOST_CHANGED, account, value);
    }

    /* ------------------------------------------------------------------ *
     * top bar ghost glyph visibility - device wide (v2 D1)
     * ------------------------------------------------------------------ */

    public static boolean showGhostIcon() {
        return prefs().getBoolean("show_ghost_icon", true);
    }

    public static void setShowGhostIcon(boolean value) {
        if (showGhostIcon() == value) {
            return;
        }
        prefs().edit().putBoolean("show_ghost_icon", value).apply();
        XtelEvents.post(XtelEvents.GHOST_CHANGED, UserConfig.selectedAccount, isGhost(UserConfig.selectedAccount));
    }

    /* ------------------------------------------------------------------ *
     * list / grid layout - per account and folder (v2 C14)
     * ------------------------------------------------------------------ */

    public static int layout(int account, int folderId) {
        return prefs().getInt(folderKey(account, folderId, "layout"), LAYOUT_LIST);
    }

    public static void setLayout(int account, int folderId, int value) {
        final int stored = layout(account, folderId);
        if (stored == value) {
            return;
        }
        prefs().edit().putInt(folderKey(account, folderId, "layout"), value).apply();
        XtelEvents.post(XtelEvents.LAYOUT_CHANGED, account, folderId, value);
    }

    /* ------------------------------------------------------------------ *
     * chat order - per account and folder (v2 C10 / C11)
     * ------------------------------------------------------------------ */

    public static int sort(int account, int folderId) {
        return prefs().getInt(folderKey(account, folderId, "sort"), SORT_MOST_VISITED);
    }

    public static void setSort(int account, int folderId, int value) {
        final int stored = sort(account, folderId);
        if (stored == value) {
            return;
        }
        prefs().edit().putInt(folderKey(account, folderId, "sort"), value).apply();
        XtelEvents.post(XtelEvents.SORT_CHANGED, account, folderId, value);
    }

    /* ------------------------------------------------------------------ *
     * device wide values
     * ------------------------------------------------------------------ */

    public static int tabsMode() {
        return prefs().getInt("tabs_mode", TABS_NAMED);
    }

    public static void setTabsMode(int value) {
        final int stored = tabsMode();
        if (stored == value) {
            return;
        }
        prefs().edit().putInt("tabs_mode", value).apply();
        XtelEvents.post(XtelEvents.TABS_MODE_CHANGED, value);
    }

    public static boolean isFullWidthMessages() {
        return prefs().getBoolean("full_width", false);
    }

    public static void setFullWidthMessages(boolean value) {
        if (isFullWidthMessages() == value) {
            return;
        }
        prefs().edit().putBoolean("full_width", value).apply();
        XtelEvents.post(XtelEvents.FULL_WIDTH_CHANGED, value);
    }

    public static int iconVariant() {
        return prefs().getInt("icon_variant", ICON_DEFAULT);
    }

    public static void setIconVariant(int value) {
        final int stored = iconVariant();
        if (stored == value) {
            return;
        }
        prefs().edit().putInt("icon_variant", value).apply();
        XtelEvents.post(XtelEvents.ICON_VARIANT_CHANGED, value);
    }

    /**
     * The "About -> reset" row of Xtel Settings. It clears only Xtel's own file; Telegram's
     * settings, folders and history are never touched by this call.
     */
    public static void resetAll() {
        prefs().edit().clear().apply();
        XtelEvents.post(XtelEvents.SETTINGS_RESET);
    }
}
