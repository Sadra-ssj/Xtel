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
     * every new message" complaint. "More & Last Seen" puts the most recently opened chat
     * first; the remaining visited chats follow by visit count and last-visit time. Unvisited
     * chats retain Telegram's newest-message order. Pinned chats stay on top in pinned order.
     *
     * The choice belongs to the folder (id + name, like the presets above), lives in the
     * account's main settings and needs nothing from the server.
     * ------------------------------------------------------------------ */

    public static final int SORT_NEWEST = 0;
    public static final int SORT_MORE_AND_LAST_SEEN = 1;

    private static final String KEY_SORT = "xtel_folder_sort";
    private static final String KEY_DEFAULT_SORT = "xtel_default_folder_sort";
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

    public static int defaultSortMode(int account) {
        int mode = MessagesController.getMainSettings(account).getInt(KEY_DEFAULT_SORT, SORT_MORE_AND_LAST_SEEN);
        return mode == SORT_NEWEST ? SORT_NEWEST : SORT_MORE_AND_LAST_SEEN;
    }

    public static void setDefaultSortMode(int account, int mode) {
        MessagesController.getMainSettings(account).edit()
                .putInt(KEY_DEFAULT_SORT, mode == SORT_NEWEST ? SORT_NEWEST : SORT_MORE_AND_LAST_SEEN)
                .apply();
        sortCache.remove(account);
    }

    /* ------------------------------------------------------------------ *
     * B9 part 1: a layout of its own for every folder - the Telegram list or
     * the square-profile grid - and B9 part 2: Ghost Mode.
     *
     * The layout is remembered per folder id in the account's main settings
     * ("0:1:0" lines: id, mode, version), so a restart or a server refresh of
     * the folder never loses it. Folders without an explicit override inherit the
     * global default selected in Xtel Settings. The same file holds the global
     * Ghost Mode switch: a preview of up to 20 messages without marking the chat seen.
     * ------------------------------------------------------------------ */

    public static final int LAYOUT_LIST = 0;
    public static final int LAYOUT_GRID = 1;

    private static final String KEY_LAYOUT = "xtel_folder_layout";
    private static final String KEY_DEFAULT_LAYOUT = "xtel_default_folder_layout";
    private static final String KEY_GHOST = "xtel_ghost_mode";

    /** account -> filter id -> layout */
    private static final SparseArray<HashMap<Integer, Integer>> layoutCache = new SparseArray<>();

    public static boolean ghostMode(int account) {
        return MessagesController.getMainSettings(account).getBoolean(KEY_GHOST, false);
    }

    public static void setGhostMode(int account, boolean value) {
        MessagesController.getMainSettings(account).edit().putBoolean(KEY_GHOST, value).apply();
    }

    public static int defaultLayoutMode(int account) {
        int mode = MessagesController.getMainSettings(account).getInt(KEY_DEFAULT_LAYOUT, LAYOUT_LIST);
        return mode == LAYOUT_GRID ? LAYOUT_GRID : LAYOUT_LIST;
    }

    public static void setDefaultLayoutMode(int account, int mode) {
        MessagesController.getMainSettings(account).edit()
                .putInt(KEY_DEFAULT_LAYOUT, mode == LAYOUT_GRID ? LAYOUT_GRID : LAYOUT_LIST)
                .apply();
        layoutCache.remove(account);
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
        return mode == null ? defaultLayoutMode(account) : mode;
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
        if (filter == null) {
            return defaultSortMode(account);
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
        Integer mode = map.get(filter.id + "|" + sortFilterName(filter));
        return mode == null ? defaultSortMode(account) : mode;
    }

    private static String sortFilterName(MessagesController.DialogFilter filter) {
        return filter.isDefault() ? "__default__" : (filter.name == null ? "" : filter.name);
    }

    public static void rememberSortMode(int account, MessagesController.DialogFilter filter, int mode) {
        if (filter == null) {
            return;
        }
        final String storedName = sortFilterName(filter);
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
        builder.append(filter.id).append(':').append(mode).append(':').append(storedName).append('\n');
        MessagesController.getMainSettings(account).edit().putString(KEY_SORT, builder.toString()).apply();
        sortCache.remove(account);
    }

    /*
     * Per-account visit history. The most recently opened chat is always first;
     * remaining visited chats are ordered by visit count, then last visit. Chats
     * never opened by the user retain Telegram's newest-message order at the end.
     * The bounded, age-pruned record is local only and never synced to Telegram.
     */
    private static final String KEY_VISITS = "xtel_dialog_visits";
    private static final int MAX_VISIT_RECORDS = 4000;
    private static final long VISIT_RETENTION_MS = 180L * 24L * 60L * 60L * 1000L;
    private static final SparseArray<HashMap<Long, VisitInfo>> visitCache = new SparseArray<>();

    private static final class VisitInfo {
        final int count;
        final long lastVisit;

        VisitInfo(int count, long lastVisit) {
            this.count = count;
            this.lastVisit = lastVisit;
        }
    }

    private static synchronized HashMap<Long, VisitInfo> visitDataFor(int account) {
        HashMap<Long, VisitInfo> visits = visitCache.get(account);
        if (visits != null) {
            return visits;
        }
        visits = new HashMap<>();
        String stored = MessagesController.getMainSettings(account).getString(KEY_VISITS, "");
        for (String line : stored.split("\n")) {
            if (line.isEmpty()) {
                continue;
            }
            String[] parts = line.split(",", 3);
            if (parts.length != 3) {
                continue;
            }
            try {
                long dialogId = Long.parseLong(parts[0]);
                int count = Integer.parseInt(parts[1]);
                long lastVisit = Long.parseLong(parts[2]);
                if (dialogId != 0 && count > 0 && lastVisit > 0) {
                    visits.put(dialogId, new VisitInfo(Math.min(count, 1000000), lastVisit));
                }
            } catch (NumberFormatException ignore) {
            }
        }
        final int beforePrune = visits.size();
        pruneVisitData(visits, System.currentTimeMillis());
        if (visits.size() != beforePrune) {
            persistVisitData(account, visits);
        }
        visitCache.put(account, visits);
        return visits;
    }

    private static void persistVisitData(int account, HashMap<Long, VisitInfo> visits) {
        if (visits.isEmpty()) {
            MessagesController.getMainSettings(account).edit().remove(KEY_VISITS).apply();
            return;
        }
        ArrayList<Long> ids = new ArrayList<>(visits.keySet());
        Collections.sort(ids);
        StringBuilder builder = new StringBuilder(ids.size() * 28);
        for (Long id : ids) {
            VisitInfo info = visits.get(id);
            if (info != null) {
                builder.append(id).append(',').append(info.count).append(',').append(info.lastVisit).append('\n');
            }
        }
        MessagesController.getMainSettings(account).edit().putString(KEY_VISITS, builder.toString()).apply();
    }

    private static void pruneVisitData(HashMap<Long, VisitInfo> visits, long now) {
        final long cutoff = now - VISIT_RETENTION_MS;
        ArrayList<Long> ids = new ArrayList<>(visits.keySet());
        for (Long id : ids) {
            VisitInfo info = visits.get(id);
            if (info == null || info.lastVisit < cutoff) {
                visits.remove(id);
            }
        }
        if (visits.size() <= MAX_VISIT_RECORDS) {
            return;
        }
        ids = new ArrayList<>(visits.keySet());
        Collections.sort(ids, (left, right) -> Long.compare(
                visits.get(left).lastVisit,
                visits.get(right).lastVisit
        ));
        final int removeCount = visits.size() - MAX_VISIT_RECORDS;
        for (int i = 0; i < removeCount; i++) {
            visits.remove(ids.get(i));
        }
    }

    /** Called once when a normal chat becomes visible, not on every app resume. */
    public static synchronized void recordVisit(int account, long dialogId) {
        if (dialogId == 0) {
            return;
        }
        HashMap<Long, VisitInfo> visits = visitDataFor(account);
        long latestVisit = 0;
        for (VisitInfo info : visits.values()) {
            if (info != null && info.lastVisit > latestVisit) {
                latestVisit = info.lastVisit;
            }
        }
        long now = System.currentTimeMillis();
        if (now <= latestVisit) {
            now = latestVisit + 1;
        }
        VisitInfo previous = visits.get(dialogId);
        int count = previous == null ? 1 : Math.min(1000000, previous.count + 1);
        visits.put(dialogId, new VisitInfo(count, now));
        pruneVisitData(visits, now);
        visitCache.put(account, visits);
        persistVisitData(account, visits);
    }

    /** Remove local visit metadata when the user permanently deletes a chat. */
    public static synchronized void removeVisit(int account, long dialogId) {
        if (dialogId == 0) {
            return;
        }
        HashMap<Long, VisitInfo> visits = visitDataFor(account);
        if (visits.remove(dialogId) != null) {
            visitCache.put(account, visits);
            persistVisitData(account, visits);
        }
    }

    private static synchronized HashMap<Long, VisitInfo> visitSnapshot(int account) {
        return new HashMap<>(visitDataFor(account));
    }

    /**
     * Re-orders one folder after all of its dialogs have been collected.
     * Pinned entries retain Telegram's pinned order. The newest user visit is
     * placed first; the rest of the visited entries are frequency-ranked.
     */
    public static void sortDialogs(int account, MessagesController.DialogFilter filter, ArrayList<TLRPC.Dialog> dialogs) {
        if (filter == null || dialogs == null || dialogs.size() < 2) {
            return;
        }
        if (sortModeFor(account, filter) != SORT_MORE_AND_LAST_SEEN) {
            return;
        }
        final HashMap<Long, VisitInfo> visits = visitSnapshot(account);
        long mostRecentDialogId = 0;
        long mostRecentVisit = Long.MIN_VALUE;
        for (Long id : visits.keySet()) {
            VisitInfo info = visits.get(id);
            if (info != null && info.lastVisit > mostRecentVisit) {
                mostRecentVisit = info.lastVisit;
                mostRecentDialogId = id;
            }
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
                final int pinned1 = filter.pinnedDialogs == null ? Integer.MIN_VALUE : filter.pinnedDialogs.get(d1.id, Integer.MIN_VALUE);
                final int pinned2 = filter.pinnedDialogs == null ? Integer.MIN_VALUE : filter.pinnedDialogs.get(d2.id, Integer.MIN_VALUE);
                if (pinned1 != Integer.MIN_VALUE && pinned2 == Integer.MIN_VALUE) {
                    return -1;
                }
                if (pinned2 != Integer.MIN_VALUE && pinned1 == Integer.MIN_VALUE) {
                    return 1;
                }
                if (pinned1 != Integer.MIN_VALUE) {
                    return 0;
                }
                final boolean recent1 = d1.id == mostRecentDialogId && mostRecentDialogId != 0;
                final boolean recent2 = d2.id == mostRecentDialogId && mostRecentDialogId != 0;
                if (recent1 != recent2) {
                    return recent1 ? -1 : 1;
                }
                final VisitInfo visit1 = visits.get(d1.id);
                final VisitInfo visit2 = visits.get(d2.id);
                if (visit1 == null && visit2 != null) {
                    return 1;
                }
                if (visit2 == null && visit1 != null) {
                    return -1;
                }
                if (visit1 != null && visit2 != null) {
                    if (visit1.count != visit2.count) {
                        return visit2.count - visit1.count;
                    }
                    if (visit1.lastVisit != visit2.lastVisit) {
                        return Long.compare(visit2.lastVisit, visit1.lastVisit);
                    }
                }
                if (d1.last_message_date != d2.last_message_date) {
                    return Long.compare(d2.last_message_date, d1.last_message_date);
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
