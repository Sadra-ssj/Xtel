package org.telegram.messenger;

import android.util.SparseArray;

import org.telegram.tgnet.TLRPC;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;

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
    private static final SparseArray<HashMap<String, Integer>> presetCache = new SparseArray<>();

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
            case PRESET_FAVOURITES: return "Chats you pinned in All chats";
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
        HashMap<String, Integer> map = presetCache.get(account);
        if (map == null) {
            map = new HashMap<>();
            String stored = MessagesController.getMainSettings(account).getString(KEY_PRESET, "");
            for (String line : stored.split("\n")) {
                String[] parts = line.split(":", 3);
                if (parts.length != 3) {
                    continue;
                }
                try {
                    map.put(parts[0] + "|" + parts[2], Integer.parseInt(parts[1]));
                } catch (NumberFormatException ignore) {
                }
            }
            presetCache.put(account, map);
        }
        Integer preset = map.get(filter.id + "|" + filter.name);
        return preset == null ? PRESET_NONE : preset;
    }

    /* ------------------------------------------------------------------ *
     * B8 part 2: one sort mode for every folder, and the icon-only tab strip.
     *
     * Telegram always orders a folder by its newest message, so a chat that receives
     * anything jumps to the top and pushes the rest of the list down - the "list jumps with
     * every new message" complaint. "More & Last Seen" orders the unread chats first (the
     * one with the most unread first) and only then by date, so a read chat no longer moves
     * when a message arrives. Pinned chats stay on top in both modes, and the sort is stable,
     * so two chats with the same unread count keep their date order.
     *
     * The choice belongs to the folder (id + name, like the presets above), lives in the
     * account's main settings and needs nothing from the server.
     * ------------------------------------------------------------------ */

    public static final int SORT_NEWEST = 0;
    public static final int SORT_MORE_AND_LAST_SEEN = 1;

    private static final String KEY_SORT = "xtel_folder_sort";
    private static final String KEY_ICON_TABS = "xtel_folder_icon_tabs";

    /** account -> "filterId|name" -> sort mode */
    private static final SparseArray<HashMap<String, Integer>> sortCache = new SparseArray<>();

    /**
     * Xtel: the folder strip shows a glyph per folder instead of "glyph + name" (the Plus look from the
     * report), so a phone with many folders fits all of them in one row. The name of the open folder is
     * written in the top bar instead of inside its tab, and long-press still reorders the strip.
     */
    public static boolean iconTabs(int account) {
        return MessagesController.getMainSettings(account).getBoolean(KEY_ICON_TABS, true);
    }

    public static void setIconTabs(int account, boolean value) {
        MessagesController.getMainSettings(account).edit().putBoolean(KEY_ICON_TABS, value).apply();
    }

    /* ------------------------------------------------------------------ *
     * B9 part 1: a layout of its own for every folder - the Telegram list or
     * the square-profile grid - and B9 part 2: Ghost Mode.
     *
     * The layout is remembered per folder id in the account's main settings
     * ("0:1:0" lines: id, mode, version), so a restart or a server refresh of
     * the folder never loses it and Telegram's own list stays the default. The
     * same file holds the one global Ghost Mode switch: a preview of up to 20
     * messages that never marks the chat as seen.
     * ------------------------------------------------------------------ */

    public static final int LAYOUT_LIST = 0;
    public static final int LAYOUT_GRID = 1;

    private static final String KEY_LAYOUT = "xtel_folder_layout";
    private static final String KEY_GHOST = "xtel_ghost_mode";

    /** account -> filter id -> layout */
    private static final SparseArray<HashMap<Integer, Integer>> layoutCache = new SparseArray<>();

    public static boolean ghostMode(int account) {
        return MessagesController.getMainSettings(account).getBoolean(KEY_GHOST, false);
    }

    public static void setGhostMode(int account, boolean value) {
        MessagesController.getMainSettings(account).edit().putBoolean(KEY_GHOST, value).apply();
    }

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

    public static int sortModeFor(int account, MessagesController.DialogFilter filter) {
        if (filter == null || filter.isDefault()) {
            return SORT_NEWEST;
        }
        HashMap<String, Integer> map = sortCache.get(account);
        if (map == null) {
            map = new HashMap<>();
            String stored = MessagesController.getMainSettings(account).getString(KEY_SORT, "");
            for (String line : stored.split("\n")) {
                String[] parts = line.split(":", 3);
                if (parts.length != 3) {
                    continue;
                }
                try {
                    map.put(parts[0] + "|" + parts[2], Integer.parseInt(parts[1]));
                } catch (NumberFormatException ignore) {
                }
            }
            sortCache.put(account, map);
        }
        Integer mode = map.get(filter.id + "|" + filter.name);
        return mode == null ? SORT_NEWEST : mode;
    }

    public static void rememberSortMode(int account, MessagesController.DialogFilter filter, int mode) {
        if (filter == null || filter.name == null) {
            return;
        }
        StringBuilder builder = new StringBuilder();
        String stored = MessagesController.getMainSettings(account).getString(KEY_SORT, "");
        if (!stored.isEmpty()) {
            for (String line : stored.split("\n")) {
                if (line.isEmpty() || line.startsWith(filter.id + ":")) {
                    continue;
                }
                builder.append(line).append('\n');
            }
        }
        builder.append(filter.id).append(':').append(mode).append(':').append(filter.name).append('\n');
        MessagesController.getMainSettings(account).edit().putString(KEY_SORT, builder.toString()).apply();
        sortCache.remove(account);
    }

    /** the unread weight of a dialog: the unread count, and a marked-as-unread chat counts as one */
    private static int unreadOf(TLRPC.Dialog d) {
        return Math.max(0, d.unread_count) + (d.unread_mark ? 1 : 0);
    }

    /**
     * Re-orders a folder's dialogs for "More & Last Seen". Called once the folder has been filled, so the
     * list is already in Telegram's own order (pinned first, then newest) and this is a stable re-sort.
     */
    public static void sortDialogs(int account, MessagesController.DialogFilter filter, ArrayList<TLRPC.Dialog> dialogs) {
        if (filter == null || dialogs == null || dialogs.size() < 2) {
            return;
        }
        if (sortModeFor(account, filter) != SORT_MORE_AND_LAST_SEEN) {
            return;
        }
        try {
            Collections.sort(dialogs, (d1, d2) -> {
                final boolean folder1 = d1 instanceof TLRPC.TL_dialogFolder;
                final boolean folder2 = d2 instanceof TLRPC.TL_dialogFolder;
                if (folder1 && !folder2) {
                    return -1;
                }
                if (folder2 && !folder1) {
                    return 1;
                }
                final int pinned1 = filter.pinnedDialogs.get(d1.id, Integer.MIN_VALUE);
                final int pinned2 = filter.pinnedDialogs.get(d2.id, Integer.MIN_VALUE);
                if (pinned1 != Integer.MIN_VALUE && pinned2 == Integer.MIN_VALUE) {
                    return -1;
                }
                if (pinned2 != Integer.MIN_VALUE && pinned1 == Integer.MIN_VALUE) {
                    return 1;
                }
                if (pinned1 != Integer.MIN_VALUE) {
                    // two pinned chats keep the order Telegram gave them
                    return 0;
                }
                final int unread1 = unreadOf(d1);
                final int unread2 = unreadOf(d2);
                if (unread1 != unread2) {
                    return unread2 - unread1;
                }
                final long date1 = d1.last_message_date;
                final long date2 = d2.last_message_date;
                if (date1 < date2) {
                    return 1;
                }
                if (date1 > date2) {
                    return -1;
                }
                return 0;
            });
        } catch (Exception e) {
            FileLog.e(e);
        }
    }

    /** the device-side half of a preset: true when the dialog belongs to the narrowed folder */
    public static boolean allows(AccountInstance accountInstance, MessagesController.DialogFilter filter, long dialogId, TLRPC.Dialog d) {
        final int preset = presetFor(accountInstance.getCurrentAccount(), filter);
        if (preset == PRESET_NONE) {
            return true;
        }
        final MessagesController messagesController = accountInstance.getMessagesController();
        if (preset == PRESET_FAVOURITES) {
            return d != null && d.pinned;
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
}
