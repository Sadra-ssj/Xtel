package org.telegram.ui.Components;

import android.content.SharedPreferences;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.NotificationCenter;
import org.telegram.ui.ChatActivity;

/**
 * Xtel item 9: one full-width bubble for every message type.
 *
 * Off by default: when off, nothing in the chat changes. When on, text, captions, link previews,
 * files, photos and videos take the whole row width, so every bubble in a chat is the same width.
 * The switch lives in Xtel Settings and is stored on the device only.
 *
 * Every width in the feature is computed here and nowhere else. MessageObject asks for the text
 * width and ChatMessageCell asks for the bubble width, both for the same row, so a bubble can never
 * be measured with one formula and its text with another (that mismatch used to push text out of the
 * bubble in a split-screen window). The numbers below mirror the cell's own drawing offsets:
 * getBackgroundDrawableRight() draws the bubble 3dp inside backgroundWidth, and textX sits 11dp
 * inside the bubble.
 */
public final class XtelFullWidth {

    private static final String KEY = "xtel_full_width";

    /** Gap kept between a bubble and the chat edge, in dp. */
    public static final int EDGE_DP = 6;
    /** ChatMessageCell draws the bubble 3dp inside backgroundWidth (getBackgroundDrawableRight). */
    public static final int DRAW_INSET_DP = 3;
    /** textX sits 11dp inside the bubble, on both sides. */
    public static final int TEXT_PADDING_DP = 11;
    /** The incoming avatar column a bubble starts after (getBackgroundDrawableLeft). */
    public static final int AVATAR_DP = 48;

    private static Boolean cached;

    private XtelFullWidth() {
    }

    public static boolean isEnabled() {
        if (cached == null) {
            final SharedPreferences prefs = MessagesController.getGlobalMainSettings();
            cached = prefs != null && prefs.getBoolean(KEY, false);
        }
        return cached;
    }

    public static void setEnabled(boolean enabled) {
        cached = enabled;
        final SharedPreferences prefs = MessagesController.getGlobalMainSettings();
        if (prefs != null) {
            prefs.edit().putBoolean(KEY, enabled).apply();
        }
        // every open chat re-measures its bubbles; cached text layouts are rebuilt too (MessageObject.checkLayout)
        for (int a = 0; a < 4; a++) {
            NotificationCenter.getInstance(a).postNotificationName(
                    NotificationCenter.updateInterfaces, MessagesController.UPDATE_MASK_ALL);
        }
    }

    /**
     * The column an incoming bubble starts after: the topics side menu or the avatar, nothing for an
     * outgoing message, which is laid out from the right edge.
     */
    public static int insetDp(boolean incoming, boolean sideMenu, boolean avatar) {
        if (!incoming) {
            return 0;
        }
        if (sideMenu) {
            return ChatActivity.SIDE_MENU_WIDTH;
        }
        if (avatar) {
            return AVATAR_DP;
        }
        return 0;
    }

    /**
     * Width the bubble covers: the chat row minus the incoming column and the gap on both edges.
     *
     * There is no minimum width on purpose. A minimum used to keep the bubble readable in a wide row,
     * but it won over a narrow one: in a split-screen window with the avatar or the topics column the
     * row can be 180dp, so a 160dp floor made the bubble wider than the row and pushed its own text
     * off the chat. The row is always the ceiling; below 1dp there is nothing left to lay out anyway.
     */
    public static int bubbleWidth(int rowWidth, int insetDp) {
        return Math.max(AndroidUtilities.dp(1), rowWidth - AndroidUtilities.dp(insetDp + EDGE_DP * 2));
    }

    /** The backgroundWidth that draws a bubble exactly bubbleWidth() wide. */
    public static int backgroundWidth(int rowWidth, int insetDp, boolean media) {
        return bubbleWidth(rowWidth, insetDp) + (media ? 0 : AndroidUtilities.dp(DRAW_INSET_DP));
    }

    /**
     * Width of the text inside a bubble: the bubble minus its padding, so text cannot leave it.
     * The floor is 1dp for the same reason bubbleWidth() has none: a floor bigger than the bubble
     * would be the very overflow this method exists to prevent.
     */
    public static int textWidth(int rowWidth, int insetDp) {
        return Math.max(AndroidUtilities.dp(1), bubbleWidth(rowWidth, insetDp) - AndroidUtilities.dp(TEXT_PADDING_DP * 2));
    }
}
