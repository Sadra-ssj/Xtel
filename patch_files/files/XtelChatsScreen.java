package org.telegram.messenger;

import android.content.SharedPreferences;
import android.text.SpannableStringBuilder;
import android.text.Spanned;
import android.text.style.ForegroundColorSpan;
import android.text.style.RelativeSizeSpan;
import android.util.SparseArray;

import org.telegram.tgnet.ConnectionsManager;
import org.telegram.tgnet.TLRPC;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;

/**
 * Xtel stage 31: the main chats screen - the top bar, the folder strip and the chat order.
 *
 * <p>The numbers the screen draws with are kept here once, so the top bar, the folder strip, the
 * grid and the stage report agree on one set of sizes:</p>
 *
 * <ul>
 *     <li>top bar: 56dp high, the three-line, magnifier and three-dot icons are 24dp and their
 *     centre sits 28dp under the top of the bar (so all three share one line), the app name starts
 *     16dp after the 48dp touch area of the three-line button and is 20sp. The name is never replaced
 *     by a connection status: the status is only the small Xtel spinner/shield next to it (item 12),
 *     and the ghost badge is 20dp, 96dp from the right edge so it never covers the magnifier, only
 *     while Ghost Mode is on - a tap turns it off with a 200ms fade and scale. While the search field
 *     is open the three-line button leaves that corner entirely (item 11).</li>
 *     <li>folder strip: 40dp high. A folder with a name draws an 18dp glyph, 8dp of padding on each
 *     side and a 4dp gap to the 13sp name. A strip of glyphs draws each folder 36dp wide and keeps
 *     its unread count as a small dot on the glyph, so eleven folders fit a 6-inch phone without
 *     scrolling. The selected folder is marked by a 3dp rounded pink line under it, which moves
 *     smoothly. In the glyph strip the name of the open folder is written next to the app name: 8dp
 *     gap, 11sp, the secondary text colour, on the app name's baseline, faded when another folder is
 *     picked.</li>
 * </ul>
 *
 * <p>The chat order is stored per folder. The default is "most visited and last seen": pinned chats
 * stay on top, then the chat the user opened last, then the chats by how often the user opened them
 * (a chat opened later wins a tie), and a chat that was never opened stays at the bottom. A message
 * that arrives never re-orders the list, because only opening a chat by the user changes the numbers
 * this class remembers. The second mode is Telegram's own "newest message" order.</p>
 *
 * <p>The visit of a chat is counted per account on the device and erased when the chat is deleted;
 * nothing about the order (or the visits) goes to the server, so Telegram's own folder content and
 * unread badge are untouched.</p>
 */
public class XtelChatsScreen {

    /* ---------------------------------------------------------------- *
     * top bar (item 10)
     * ---------------------------------------------------------------- */

    /** the bar is 56dp high on a phone in portrait - the same height Telegram already uses */
    public static final int TOP_BAR_DP = 56;
    /** the three-line, magnifier and three-dot icons are 24dp, centred 28dp under the top of the bar */
    public static final int TOP_BAR_ICON_DP = 24;
    public static final int TOP_BAR_ICON_CENTER_DP = 28;
    /** the app name starts 16dp after the 48dp touch area of the three-line button */
    public static final int TOP_BAR_NAME_START_DP = 16;
    /** the three-line button is 48dp wide, so the title starts at 64dp from the left edge */
    public static final int TOP_BAR_NAME_LEFT_DP = 48 + TOP_BAR_NAME_START_DP;
    /** Telegram starts a title at 18dp when the screen has no back button (the offset we replace) */
    public static final int TOP_BAR_TEXT_LEFT_DP = 18;
    /** the ghost glyph sits 96dp from the right edge, clear of the magnifier's 48dp touch area */
    public static final int TOP_BAR_GHOST_RIGHT_DP = 96;
    /** the app name is 20sp (Telegram's own portrait title size) */
    public static final int TOP_BAR_NAME_SP = 20;
    /** the ghost glyph left of the magnifier, only while Ghost Mode is on */
    public static final int TOP_BAR_GHOST_DP = 20;
    /** the ghost glyph fades and shrinks away in 200ms when it is tapped */
    public static final int GHOST_FADE_MS = 200;

    /* ---------------------------------------------------------------- *
     * folder strip (item 13)
     * ---------------------------------------------------------------- */

    /** the strip is 40dp high */
    public static final int FOLDER_STRIP_DP = 40;
    /** a named folder: an 18dp glyph and 8dp of padding on each side */
    public static final int FOLDER_ICON_DP = 18;
    public static final int FOLDER_PADDING_DP = 8;
    /** the 4dp gap between the glyph and the 13sp name */
    public static final int FOLDER_ICON_GAP_DP = 4;
    public static final int FOLDER_NAME_SP = 13;
    /** the selected folder is marked by a 3dp rounded pink line under it */
    public static final int FOLDER_SELECTION_DP = 3;
    /**
     * A glyph-only folder is 36dp wide and keeps its unread count as a small dot on the glyph instead
     * of a pill beside it, so eleven folders fit one 6-inch phone row without scrolling.
     */
    public static final int FOLDER_ICON_ONLY_DP = 36;
    /** the open folder's name next to the app name: 8dp gap, 11sp, secondary colour */
    public static final int TOP_BAR_FOLDER_NAME_GAP_DP = 8;
    public static final int TOP_BAR_FOLDER_NAME_SP = 11;

    /* ---------------------------------------------------------------- *
     * list style (item 4)
     * ---------------------------------------------------------------- */

    /** item 4: the eye of the list row, 20dp, in the middle of the row at its end */
    public static final int LIST_EYE_DP = 20;
    /** item 4: the eye draws 20dp but takes a 30dp touch area, so it is easy to hit */
    public static final int LIST_EYE_TOUCH_DP = 30;
    /** item 4: the list eye previews the last five accessible messages */
    public static final int LIST_PREVIEW_MESSAGES = 5;

    private static final String KEY_LIST_STYLE = "xtel_list_style";

    /** the grid appears and fades in from 96% to 100% in 180ms, once, the first time it is shown */
    public static final int GRID_APPEAR_MS = 180;
    /** switching between the list and the grid cross-fades in 200ms */
    public static final int LAYOUT_CROSS_FADE_MS = 200;

    /* ---------------------------------------------------------------- *
     * chat order (item 3)
     * ---------------------------------------------------------------- */

    /** the default: pinned, then the chat opened last, then the chats opened most; never-opened last */
    public static final int ORDER_MOST_VISITED = 0;
    /** Telegram's own order: the chat with the newest message on top */
    public static final int ORDER_NEWEST = 1;

    private static final String KEY_ORDER = "xtel_folder_order";
    private static final String KEY_VISITS = "xtel_chat_visits";

    /** account -> filter id -> order mode */
    private static final SparseArray<HashMap<Integer, Integer>> orderCache = new SparseArray<>();
    /** account -> dialog id -> {opens, lastOpen} */
    private static final SparseArray<HashMap<Long, long[]>> visitCache = new SparseArray<>();

    /** a switch row of the chats menu: the value changes inside the row, no page opens */
    public interface ToggleHandler {
        void onToggle(boolean checked);
    }

    /* ---------------------------------------------------------------- *
     * top bar helpers
     * ---------------------------------------------------------------- */

    /** the Xtel brand plus the open folder's name, on one baseline, as the bar title */
    public static CharSequence titleWithFolder(CharSequence brand, CharSequence folderName, int secondaryColor) {
        if (folderName == null || folderName.length() == 0) {
            return brand;
        }
        final SpannableStringBuilder builder = new SpannableStringBuilder();
        builder.append(brand == null ? "" : brand);
        final int start = builder.length();
        builder.append("  ");
        builder.append(folderName);
        final int end = builder.length();
        // item 13: 11sp in 20sp text, the secondary colour, and the two spaces are the 8dp gap
        builder.setSpan(new RelativeSizeSpan((float) TOP_BAR_FOLDER_NAME_SP / TOP_BAR_NAME_SP), start, end, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        builder.setSpan(new ForegroundColorSpan(secondaryColor), start, end, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        return builder;
    }

    /** Ghost Mode is one value for the whole app: the top bar, the menu and Xtel Settings read it */
    public static boolean ghostOn(int account) {
        return XtelChatFolders.ghostMode(account);
    }

    /** item 4: the top bar glyph and the menu switch both change this one value */
    public static void setGhostOn(int account, boolean on) {
        XtelChatFolders.setGhostMode(account, on);
    }

    /** whether the ghost glyph may be shown in the top bar at all (Xtel Settings / 3-dots) */
    public static boolean ghostIconVisible() {
        return com.xtel.core.XtelSettings.showGhostIcon();
    }

    /**
     * Item 4: the Xtel list style. The last-message line is gone, so the title sits in the middle of
     * the row, and the row gets its own 20dp eye that previews the last five messages. It is on by
     * default, one value for the whole app, and the list rows read it while they draw.
     */
    public static boolean listStyleOn(int account) {
        return MessagesController.getMainSettings(account).getBoolean(KEY_LIST_STYLE, true);
    }

    /** item 4: one switch for every list row, so two folders can never disagree */
    public static void setListStyleOn(int account, boolean on) {
        MessagesController.getMainSettings(account).edit().putBoolean(KEY_LIST_STYLE, on).apply();
    }

    /** true when a proxy is picked and switched on (Telegram's own flag, not a second one) */
    public static boolean proxyOn() {
        return SharedConfig.isProxyEnabled();
    }

    /**
     * Switches the proxy on or off through Telegram's own setting. Returns false when there is no
     * proxy to switch on yet - the menu row then opens the proxy page instead.
     */
    public static boolean setProxyOn(boolean on) {
        if (on && (SharedConfig.proxyList.isEmpty() || SharedConfig.currentProxy == null)) {
            return false;
        }
        final SharedPreferences.Editor editor = MessagesController.getGlobalMainSettings().edit();
        editor.putBoolean("proxy_enabled", on);
        editor.commit();
        if (SharedConfig.currentProxy != null) {
            ConnectionsManager.setProxySettings(on, SharedConfig.currentProxy.settings);
        }
        NotificationCenter.getGlobalInstance().postNotificationName(NotificationCenter.proxySettingsChanged);
        return true;
    }

    /* ---------------------------------------------------------------- *
     * chat order (item 3)
     * ---------------------------------------------------------------- */

    public static int orderModeFor(int account, MessagesController.DialogFilter filter) {
        if (filter == null || filter.isDefault()) {
            return ORDER_MOST_VISITED;
        }
        HashMap<Integer, Integer> map = orderCache.get(account);
        if (map == null) {
            map = new HashMap<>();
            final String stored = MessagesController.getMainSettings(account).getString(KEY_ORDER, "");
            for (String line : stored.split("\n")) {
                String[] parts = line.split(":", 2);
                if (parts.length != 2) {
                    continue;
                }
                try {
                    map.put(Integer.parseInt(parts[0]), Integer.parseInt(parts[1]));
                } catch (NumberFormatException ignore) {
                }
            }
            orderCache.put(account, map);
        }
        final Integer mode = map.get(filter.id);
        return mode == null ? ORDER_MOST_VISITED : mode;
    }

    public static void rememberOrderMode(int account, MessagesController.DialogFilter filter, int mode) {
        if (filter == null || filter.name == null) {
            return;
        }
        final StringBuilder builder = new StringBuilder();
        final String stored = MessagesController.getMainSettings(account).getString(KEY_ORDER, "");
        if (!stored.isEmpty()) {
            for (String line : stored.split("\n")) {
                if (line.isEmpty() || line.startsWith(filter.id + ":")) {
                    continue;
                }
                builder.append(line).append('\n');
            }
        }
        builder.append(filter.id).append(':').append(mode).append('\n');
        MessagesController.getMainSettings(account).edit().putString(KEY_ORDER, builder.toString()).apply();
        orderCache.remove(account);
    }

    /** account -> dialog id -> {opens, lastOpen}; read once from the main settings, then cached */
    private static HashMap<Long, long[]> visitsOf(int account) {
        HashMap<Long, long[]> map = visitCache.get(account);
        if (map == null) {
            map = new HashMap<>();
            final String stored = MessagesController.getMainSettings(account).getString(KEY_VISITS, "");
            for (String line : stored.split("\n")) {
                String[] parts = line.split(":");
                if (parts.length != 3) {
                    continue;
                }
                try {
                    map.put(Long.parseLong(parts[0]), new long[]{Long.parseLong(parts[1]), Long.parseLong(parts[2])});
                } catch (NumberFormatException ignore) {
                }
            }
            visitCache.put(account, map);
        }
        return map;
    }

    private static void saveVisits(int account, HashMap<Long, long[]> map) {
        final StringBuilder builder = new StringBuilder();
        for (HashMap.Entry<Long, long[]> entry : map.entrySet()) {
            builder.append(entry.getKey()).append(':').append(entry.getValue()[0]).append(':').append(entry.getValue()[1]).append('\n');
        }
        MessagesController.getMainSettings(account).edit().putString(KEY_VISITS, builder.toString()).apply();
        visitCache.put(account, map);
    }

    /**
     * Item 3: the user opened this chat from the chats screen. Only this call re-orders the list - a
     * message that arrives never touches the counter, so the list stays where the finger left it.
     */
    public static void recordVisit(int account, long dialogId) {
        if (dialogId == 0) {
            return;
        }
        final HashMap<Long, long[]> map = visitsOf(account);
        final long[] visits = map.get(dialogId);
        final long[] updated;
        if (visits == null) {
            updated = new long[]{1, System.currentTimeMillis()};
        } else {
            updated = new long[]{visits[0] + 1, System.currentTimeMillis()};
        }
        map.put(dialogId, updated);
        saveVisits(account, map);
    }

    /** Item 3: once a chat is deleted, its visits are erased as well, so a new chat starts at zero */
    public static void forgetVisit(int account, long dialogId) {
        final HashMap<Long, long[]> map = visitsOf(account);
        if (map.remove(dialogId) != null) {
            saveVisits(account, map);
        }
    }

    /** the last time the user opened the chat, 0 when they never did */
    private static long lastOpen(int account, long dialogId) {
        final long[] visits = visitsOf(account).get(dialogId);
        return visits == null ? 0 : visits[1];
    }

    /** how often the user opened the chat, 0 when they never did */
    private static long opens(int account, long dialogId) {
        final long[] visits = visitsOf(account).get(dialogId);
        return visits == null ? 0 : visits[0];
    }

    /**
     * Item 3: re-orders one folder once it is filled. The list arrives in Telegram's own order
     * (pinned first, then newest), so "newest message" is simply left as it is. For "most visited"
     * the pinned chats keep the top in Telegram's order, then the user's own visits decide; a chat
     * that was never opened stays at the bottom. The order is stable, so two chats with the same
     * numbers keep the order they already had.
     */
    public static void order(int account, MessagesController.DialogFilter filter, ArrayList<TLRPC.Dialog> dialogs) {
        if (filter == null || dialogs == null || dialogs.size() < 2) {
            return;
        }
        if (orderModeFor(account, filter) != ORDER_MOST_VISITED) {
            return;
        }
        final HashMap<Long, long[]> map = visitsOf(account);
        // Keep the most recently opened *unpinned* chat directly below the pinned block.
        // All remaining opened chats are ranked by visit count, then by last-open time.
        // Collections.sort is stable, so never-opened chats retain Telegram's incoming order.
        long mostRecentUnpinnedId = 0;
        long mostRecentUnpinnedAt = 0;
        for (int i = 0; i < dialogs.size(); i++) {
            final TLRPC.Dialog dialog = dialogs.get(i);
            if (dialog == null || dialog instanceof TLRPC.TL_dialogFolder
                    || filter.pinnedDialogs.get(dialog.id, Integer.MIN_VALUE) != Integer.MIN_VALUE) {
                continue;
            }
            final long[] visits = map.get(dialog.id);
            final long lastOpen = visits == null ? 0 : visits[1];
            if (lastOpen > mostRecentUnpinnedAt) {
                mostRecentUnpinnedAt = lastOpen;
                mostRecentUnpinnedId = dialog.id;
            }
        }
        // The lambda below may only read final (or effectively final) locals; the loop above
        // keeps assigning these, so they are copied once before the sort.
        final long recentUnpinnedId = mostRecentUnpinnedId;
        try {
            Collections.sort(dialogs, (d1, d2) -> {
                final boolean folder1 = d1 instanceof TLRPC.TL_dialogFolder;
                final boolean folder2 = d2 instanceof TLRPC.TL_dialogFolder;
                if (folder1 != folder2) {
                    return folder1 ? -1 : 1;
                }
                final int pinned1 = filter.pinnedDialogs.get(d1.id, Integer.MIN_VALUE);
                final int pinned2 = filter.pinnedDialogs.get(d2.id, Integer.MIN_VALUE);
                final boolean isPinned1 = pinned1 != Integer.MIN_VALUE;
                final boolean isPinned2 = pinned2 != Integer.MIN_VALUE;
                if (isPinned1 != isPinned2) {
                    return isPinned1 ? -1 : 1;
                }
                if (isPinned1) {
                    // Preserve Telegram's explicit pin order without changing it.
                    return 0;
                }
                if (d1.id == recentUnpinnedId && d2.id != recentUnpinnedId) {
                    return -1;
                }
                if (d2.id == recentUnpinnedId && d1.id != recentUnpinnedId) {
                    return 1;
                }
                final long[] visits1 = map.get(d1.id);
                final long[] visits2 = map.get(d2.id);
                final long opens1 = visits1 == null ? 0 : visits1[0];
                final long opens2 = visits2 == null ? 0 : visits2[0];
                if (opens1 != opens2) {
                    return opens1 > opens2 ? -1 : 1;
                }
                final long last1 = visits1 == null ? 0 : visits1[1];
                final long last2 = visits2 == null ? 0 : visits2[1];
                if (last1 != last2) {
                    return last1 > last2 ? -1 : 1;
                }
                return 0;
            });
        } catch (Exception e) {
            FileLog.e(e);
        }
    }
}
