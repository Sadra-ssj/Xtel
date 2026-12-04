package com.xtel.core;

import org.telegram.messenger.NotificationCenter;

/**
 * Xtel's change events, carried on Telegram's own {@link NotificationCenter}.
 *
 * <p>Telegram's notification ids are small constants registered in one class; an id of our own must
 * therefore start far above them so the two can never collide. Every Xtel setting posts exactly one
 * event after it is stored, and every surface that shows that setting observes it and updates in
 * place, without a restart (v2 directive, section 7).</p>
 */
public final class XtelEvents {

    /** Xtel ids begin here; Telegram's own ids stay in the low thousands. */
    private static final int BASE = 900_000;

    /** args: (int account, boolean ghostOn) */
    public static final int GHOST_CHANGED = BASE + 1;
    /** args: (int account, int folderId, int layout) */
    public static final int LAYOUT_CHANGED = BASE + 2;
    /** args: (int account, int folderId, int sort) */
    public static final int SORT_CHANGED = BASE + 3;
    /** args: (int tabsMode) */
    public static final int TABS_MODE_CHANGED = BASE + 4;
    /** args: (boolean fullWidth) */
    public static final int FULL_WIDTH_CHANGED = BASE + 5;
    /** args: (int iconVariant) */
    public static final int ICON_VARIANT_CHANGED = BASE + 6;
    /** args: none - every surface re-reads XtelSettings */
    public static final int SETTINGS_RESET = BASE + 7;

    private XtelEvents() {
    }

    /** posts on the calling thread, like Telegram's own postNotificationName */
    public static void post(int event) {
        NotificationCenter.getGlobalInstance().postNotificationName(event);
    }

    public static void post(int event, Object... args) {
        NotificationCenter.getGlobalInstance().postNotificationName(event, args);
    }
}
