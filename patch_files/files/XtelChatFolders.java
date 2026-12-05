package org.telegram.messenger;

import android.util.SparseArray;

import org.telegram.tgnet.TLRPC;

import com.xtel.core.XtelSettings;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;

/**
 * Xtel item 4 / item 22: the ready-made chat folders.
 *
 * <p>Seven folders can be created with one tap from the Folders screen. Four of them are plain Telegram
 * filters - users, groups, channels and bots - and need nothing from this class beyond the preset table.</p>
 *
 * <p>Telegram's filter flags only know "groups", "broadcasts", "bots", "contacts" and "non contacts", so
 * supergroups, favourites and owner cannot be sent to the server as they are. Those three are really
 * created as their closest server filter (groups / all chats / groups+channels) and are narrowed on the
 * device by {@link #allows}, which every folder membership check goes through. The preset is remembered
 * per folder id and name in the account's main settings, so it survives a restart and a server refresh,
 * and renaming or recreating a folder with another id drops it.</p>
 *
 * <p>Known limitation, also written in the stage report: the unread badge of a narrowed folder still
 * comes from the server, so it counts the wider server filter.</p>
 */
public class XtelChatFolders {

    public static final int PRESET_NONE = 0;
    public static final int PRESET_USERS = 1;
    public static final int PRESET_GROUPS = 2;
    public static final int PRESET_SUPERGROUPS = 3;
    public static final int PRESET_CHANNELS = 4;
    public static final int PRESET_BOTS = 5;
    public static final int PRESET_FAVOURITES = 6;
    public static final int PRESET_OWNER = 7;
    public static final int PRESET_LAST = PRESET_OWNER;

    /** synthetic ids in the suggestion list; they never reach the server, the folder gets a real id */
    private static final int FIRST_SUGGESTION_ID = 9901;
    private static final String KEY_PRESET = "xtel_folder_preset";

    /** account -> "filterId|name" -> preset, so a chat list sort does not parse the settings for every row */
    private static final SparseArray<HashMap<Integer, Integer>> presetCache = new SparseArray<>();

    public static String title(int preset) {
        switch (preset) {
            case PRESET_USERS: return "Users";
            case PRESET_GROUPS: return "Groups";
            case PRESET_SUPERGROUPS: return "Supergroups";
            case PRESET_CHANNELS: return "Channels";
            case PRESET_BOTS: return "Bots";
            case PRESET_FAVOURITES: return "Favourites";
            case PRESET_OWNER: return "Owner";
            default: return "";
        }
    }

    public static String description(int preset) {
        switch (preset) {
            case PRESET_USERS: return "Private chats with people";
            case PRESET_GROUPS: return "Classic group chats";
            case PRESET_SUPERGROUPS: return "Groups with more than 200 members";
            case PRESET_CHANNELS: return "Broadcast channels";
            case PRESET_BOTS: return "Chats with bots";
            case PRESET_FAVOURITES: return "Chats you marked as favourites";
            case PRESET_OWNER: return "Groups and channels you own";
            default: return "";
        }
    }

    /** the closest server filter; the rest is narrowed on the device in {@link #allows} */
    private static int flags(int preset) {
        switch (preset) {
            case PRESET_USERS:
                return MessagesController.DIALOG_FILTER_FLAG_CONTACTS | MessagesController.DIALOG_FILTER_FLAG_NON_CONTACTS;
            case PRESET_GROUPS:
            case PRESET_SUPERGROUPS:
                return MessagesController.DIALOG_FILTER_FLAG_GROUPS | MessagesController.DIALOG_FILTER_FLAG_EXCLUDE_ARCHIVED;
            case PRESET_CHANNELS:
                return MessagesController.DIALOG_FILTER_FLAG_CHANNELS | MessagesController.DIALOG_FILTER_FLAG_EXCLUDE_ARCHIVED;
            case PRESET_BOTS:
                return MessagesController.DIALOG_FILTER_FLAG_BOTS;
            case PRESET_FAVOURITES:
                return MessagesController.DIALOG_FILTER_FLAG_ALL_CHATS;
            case PRESET_OWNER:
                return MessagesController.DIALOG_FILTER_FLAG_GROUPS | MessagesController.DIALOG_FILTER_FLAG_CHANNELS | MessagesController.DIALOG_FILTER_FLAG_EXCLUDE_ARCHIVED;
            default:
                return 0;
        }
    }

    /** the rows shown above the server's own suggestions; a folder with the same name hides its preset */
    public static ArrayList<TLRPC.TL_dialogFilterSuggested> suggestions(int account) {
        ArrayList<TLRPC.TL_dialogFilterSuggested> result = new ArrayList<>();
        ArrayList<MessagesController.DialogFilter> filters = MessagesController.getInstance(account).getDialogFilters();
        for (int preset = PRESET_USERS; preset <= PRESET_LAST; preset++) {
            String name = title(preset);
            boolean take = true;
            for (int a = 0; a < filters.size(); a++) {
                MessagesController.DialogFilter filter = filters.get(a);
                if (filter != null && filter.name != null && filter.name.equalsIgnoreCase(name)) {
                    take = false;
                    break;
                }
            }
            if (take) {
                result.add(suggestion(preset));
            }
        }
        return result;
    }

    private static TLRPC.TL_dialogFilterSuggested suggestion(int preset) {
        TLRPC.TL_dialogFilterSuggested suggested = new TLRPC.TL_dialogFilterSuggested();
        suggested.description = description(preset);
        TLRPC.TL_dialogFilter filter = new TLRPC.TL_dialogFilter();
        filter.id = FIRST_SUGGESTION_ID + preset;
        filter.title = new TLRPC.TL_textWithEntities();
        filter.title.text = title(preset);
        filter.title.entities = new ArrayList<>();
        filter.pinned_peers = new ArrayList<>();
        filter.include_peers = new ArrayList<>();
        filter.exclude_peers = new ArrayList<>();
        final int flags = flags(preset);
        filter.contacts = (flags & MessagesController.DIALOG_FILTER_FLAG_CONTACTS) != 0;
        filter.non_contacts = (flags & MessagesController.DIALOG_FILTER_FLAG_NON_CONTACTS) != 0;
        filter.groups = (flags & MessagesController.DIALOG_FILTER_FLAG_GROUPS) != 0;
        filter.broadcasts = (flags & MessagesController.DIALOG_FILTER_FLAG_CHANNELS) != 0;
        filter.bots = (flags & MessagesController.DIALOG_FILTER_FLAG_BOTS) != 0;
        filter.exclude_archived = (flags & MessagesController.DIALOG_FILTER_FLAG_EXCLUDE_ARCHIVED) != 0;
        suggested.filter = filter;
        return suggested;
    }

    /** the preset a suggestion row stands for, or none when the row came from the server */
    public static int presetOf(TLRPC.TL_dialogFilterSuggested suggested) {
        if (suggested == null || suggested.filter == null) {
            return PRESET_NONE;
        }
        final int preset = suggested.filter.id - FIRST_SUGGESTION_ID;
        return preset >= PRESET_USERS && preset <= PRESET_LAST ? preset : PRESET_NONE;
    }

    public static void rememberPreset(int account, int filterId, String name, int preset) {
        if (preset == PRESET_NONE || name == null) {
            return;
        }
        StringBuilder builder = new StringBuilder();
        String stored = MessagesController.getMainSettings(account).getString(KEY_PRESET, "");
        if (!stored.isEmpty()) {
            for (String line : stored.split("\n")) {
                if (line.isEmpty() || line.startsWith(filterId + ":")) {
                    continue;
                }
                builder.append(line).append('\n');
            }
        }
        builder.append(filterId).append(':').append(preset).append(':').append(name).append('\n');
        MessagesController.getMainSettings(account).edit().putString(KEY_PRESET, builder.toString()).apply();
        presetCache.remove(account);
    }

    public static int presetFor(int account, MessagesController.DialogFilter filter) {
        if (filter == null) {
            return PRESET_NONE;
        }
        HashMap<Integer, Integer> map = presetCache.get(account);
        if (map == null) {
            map = new HashMap<>();
            String stored = MessagesController.getMainSettings(account).getString(KEY_PRESET, "");
            for (String line : stored.split("\n")) {
                String[] parts = line.split(":", 3);
                if (parts.length != 3) {
                    continue;
                }
                try {
                    // The server filter id is the stable per-account identity. The saved name is
                    // retained only for backwards compatibility with the previous format.
                    map.put(Integer.parseInt(parts[0]), Integer.parseInt(parts[1]));
                } catch (NumberFormatException ignore) {
                }
            }
            presetCache.put(account, map);
        }
        Integer preset = map.get(filter.id);
        return preset == null ? PRESET_NONE : preset;
    }

    /** the device-side half of a preset: true when the dialog belongs to the narrowed folder */
    public static boolean allows(AccountInstance accountInstance, MessagesController.DialogFilter filter, long dialogId, TLRPC.Dialog d) {
        final int preset = presetFor(accountInstance.getCurrentAccount(), filter);
        if (preset == PRESET_NONE) {
            return true;
        }
        final MessagesController messagesController = accountInstance.getMessagesController();
        if (preset == PRESET_FAVOURITES) {
            return isFavorite(accountInstance.getCurrentAccount(), dialogId);
        }
        if (preset == PRESET_USERS) {
            if (dialogId > 0) {
                TLRPC.User user = messagesController.getUser(dialogId);
                return user == null || !user.bot;
            }
            return true;
        }
        if (preset == PRESET_BOTS) {
            return true;
        }
        if (preset == PRESET_CHANNELS) {
            if (dialogId >= 0) {
                return true;
            }
            TLRPC.Chat chat = messagesController.getChat(-dialogId);
            return chat == null || ChatObject.isChannelAndNotMegaGroup(chat);
        }
        // groups, supergroups and owner are all chats
        if (dialogId >= 0) {
            return false;
        }
        TLRPC.Chat chat = messagesController.getChat(-dialogId);
        if (chat == null) {
            return true;
        }
        final boolean supergroup = ChatObject.isChannel(chat) && chat.megagroup;
        if (preset == PRESET_GROUPS) {
            return !supergroup;
        }
        if (preset == PRESET_SUPERGROUPS) {
            return supergroup;
        }
        return chat.creator || chat.admin_rights != null && chat.admin_rights.add_admins;
    }

    /* ------------------------------------------------------------------ *
     * The look of the folder strip itself: icon-only tabs and the per-folder
     * list/grid layout.
     *
     * This is not the folder order - that moved to {@link XtelChatsScreen} with
     * the "most visited" sort - so it stays here: the icon-tabs switch and the
     * layout of every folder id live in the account's main settings, and the
     * layout is kept per folder ("id:mode:version" lines) so a restart or a
     * server refresh never loses it while the list stays the default.
     * ------------------------------------------------------------------ */

    /*
     * Favourites are local per-account dialog identities, deliberately independent of Telegram pins.
     * On first use, migrate the previous Xtel behaviour (pinned chats) once so existing memberships
     * survive the change. The saved dialog ids remain valid if the folder is renamed or reordered.
     */
    private static final String KEY_FAVORITES = "xtel_favorites_dialogs";
    private static final String KEY_FAVORITES_MIGRATED = "xtel_favorites_migrated_v1";
    private static final SparseArray<HashSet<Long>> favoriteCache = new SparseArray<>();

    private static HashSet<Long> favoritesOf(int account) {
        HashSet<Long> favorites = favoriteCache.get(account);
        if (favorites == null) {
            favorites = new HashSet<>();
            String stored = MessagesController.getMainSettings(account).getString(KEY_FAVORITES, "");
            for (String value : stored.split(",")) {
                try {
                    if (!value.isEmpty()) {
                        favorites.add(Long.parseLong(value));
                    }
                } catch (NumberFormatException ignore) {
                }
            }
            favoriteCache.put(account, favorites);
        }
        return favorites;
    }

    private static void saveFavorites(int account, HashSet<Long> favorites) {
        StringBuilder value = new StringBuilder();
        for (Long dialogId : favorites) {
            if (value.length() > 0) {
                value.append(',');
            }
            value.append(dialogId);
        }
        MessagesController.getMainSettings(account).edit().putString(KEY_FAVORITES, value.toString()).apply();
        favoriteCache.put(account, favorites);
    }

    private static void migrateLegacyFavorites(int account) {
        if (MessagesController.getMainSettings(account).getBoolean(KEY_FAVORITES_MIGRATED, false)) {
            return;
        }
        ArrayList<TLRPC.Dialog> dialogs = MessagesController.getInstance(account).getAllDialogs();
        // An empty list can mean the account has not loaded its dialogs yet. Retry on the next
        // membership check instead of recording an incomplete migration.
        if (dialogs == null || dialogs.isEmpty()) {
            return;
        }
        HashSet<Long> favorites = favoritesOf(account);
        for (int i = 0; i < dialogs.size(); i++) {
            TLRPC.Dialog dialog = dialogs.get(i);
            if (dialog != null && dialog.pinned && dialog.id != 0) {
                favorites.add(dialog.id);
            }
        }
        saveFavorites(account, favorites);
        MessagesController.getMainSettings(account).edit().putBoolean(KEY_FAVORITES_MIGRATED, true).apply();
    }

    public static boolean isFavorite(int account, long dialogId) {
        if (dialogId == 0) {
            return false;
        }
        migrateLegacyFavorites(account);
        return favoritesOf(account).contains(dialogId);
    }

    public static void setFavorite(int account, long dialogId, boolean favorite) {
        if (dialogId == 0) {
            return;
        }
        migrateLegacyFavorites(account);
        HashSet<Long> favorites = new HashSet<>(favoritesOf(account));
        if (favorite) {
            favorites.add(dialogId);
        } else {
            favorites.remove(dialogId);
        }
        saveFavorites(account, favorites);
    }

    public static boolean toggleFavorite(int account, long dialogId) {
        boolean next = !isFavorite(account, dialogId);
        setFavorite(account, dialogId, next);
        return next;
    }

    private static final String KEY_ICON_TABS = "xtel_folder_icon_tabs";
    private static final String KEY_LAYOUT = "xtel_folder_layout";
    private static final String KEY_GHOST = "xtel_ghost_mode";

    public static final int LAYOUT_LIST = 0;
    public static final int LAYOUT_GRID = 1;

    /** User preference for the grid's maximum column count; measured width can still reduce it. */
    private static final String KEY_GRID_COLUMNS = "xtel_grid_columns";
    public static int gridColumns(int account) {
        int value = MessagesController.getMainSettings(account).getInt(KEY_GRID_COLUMNS, 4);
        return value == 5 ? 5 : 4;
    }
    public static void setGridColumns(int account, int columns) {
        MessagesController.getMainSettings(account).edit().putInt(KEY_GRID_COLUMNS, columns == 5 ? 5 : 4).apply();
    }

    /** account -> filter id -> layout */
    private static final SparseArray<HashMap<Integer, Integer>> layoutCache = new SparseArray<>();

    /**
     * Xtel item 4: the folder strip shows a glyph per folder instead of "glyph + name" (the
     * Plus look), so a phone with many folders fits all of them in one row. The name of the open
     * folder is written in the top bar instead of inside its tab, and long-press still reorders.
     */
    public static boolean iconTabs(int account) {
        return MessagesController.getMainSettings(account).getBoolean(KEY_ICON_TABS, true);
    }

    public static void setIconTabs(int account, boolean value) {
        MessagesController.getMainSettings(account).edit().putBoolean(KEY_ICON_TABS, value).apply();
    }

    /** Xtel item 5: the layout of one folder - Telegram's list or the square-profile grid */
    public static int layoutMode(int account, int filterId) {
        HashMap<Integer, Integer> map = layoutCache.get(account);
        if (map == null) {
            map = new HashMap<>();
            String stored = MessagesController.getMainSettings(account).getString(KEY_LAYOUT, "");
            for (String line : stored.split("\n")) {
                String[] parts = line.split(":", 3);
                if (parts.length < 2) {
                    continue;
                }
                try {
                    map.put(Integer.parseInt(parts[0]), Integer.parseInt(parts[1]));
                } catch (NumberFormatException ignore) {
                }
            }
            layoutCache.put(account, map);
        }
        Integer mode = map.get(filterId);
        return mode == null ? LAYOUT_LIST : mode;
    }

    public static void setLayoutMode(int account, int filterId, int mode) {
        StringBuilder builder = new StringBuilder();
        String stored = MessagesController.getMainSettings(account).getString(KEY_LAYOUT, "");
        if (!stored.isEmpty()) {
            for (String line : stored.split("\n")) {
                if (line.isEmpty() || line.startsWith(filterId + ":")) {
                    continue;
                }
                builder.append(line).append('\n');
            }
        }
        builder.append(filterId).append(':').append(mode).append(":0\n");
        MessagesController.getMainSettings(account).edit().putString(KEY_LAYOUT, builder.toString()).apply();
        layoutCache.remove(account);
    }

    /**
     * Xtel items 10 and 13: the one global Ghost Mode switch, read by the rest of the app.
     * {@link XtelChatsScreen} keeps the preview and the top-bar glyph on top of this setting.
     */
    /** Delegated to XtelSettings (with fallback on the legacy key); kept so old callers compile. */
    public static boolean ghostMode(int account) {
        return XtelSettings.isGhost(account);
    }

    /** Delegated to XtelSettings (writes both keys); kept so old callers compile. */
    public static void setGhostMode(int account, boolean value) {
        XtelSettings.setGhost(account, value);
    }
}
