package com.xtel.design;

/**
 * The one place the Xtel design dimensions live (v2 directive, section 6).
 *
 * <p>Every feature reads these constants through {@code AndroidUtilities.dp(...)} or
 * {@code dpf(...)}; raw dp numbers in feature code are a bug, because retuning the app must be a
 * single edit. Values are the agreed starting targets, not measurements of any other app.</p>
 */
public final class XtelDimens {

    private XtelDimens() {
    }

    /* toolbar */
    public static final int TOOLBAR_DP = 56;
    public static final int TOOLBAR_ICON_DP = 24;
    public static final int TOUCH_TARGET_DP = 48;
    public static final int APP_TITLE_SP = 20;

    /* folder tabs */
    public static final int FOLDER_TABS_DP = 44;
    public static final int FOLDER_ICON_DP = 20;
    public static final int FOLDER_LABEL_SP = 13;
    public static final int FOLDER_TITLE_BESIDE_SP = 11;
    public static final int FOLDER_SELECTION_DP = 3;

    /* chat list */
    public static final int LIST_ROW_DP = 72;
    public static final int LIST_AVATAR_DP = 54;
    public static final int LIST_PREVIEW_ICON_DP = 20;
    public static final int LIST_PREVIEW_MESSAGES = 5;

    /* grid */
    public static final int GRID_AVATAR_RADIUS_DP = 14;
    public static final int GRID_LABEL_SP = 12;
    public static final int GRID_PREVIEW_ICON_DP = 20;
    public static final int GRID_PREVIEW_MESSAGES = 20;

    /* messages */
    public static final int MESSAGE_MARGIN_DP = 12;
    public static final int MESSAGE_RADIUS_DP = 14;

    /* sheets, menus, drawer */
    public static final int SHEET_TOP_RADIUS_DP = 16;
    public static final int MENU_ROW_DP = 48;
    public static final int DRAWER_MAX_DP = 320;
    /** the drawer never takes more than this share of the window */
    public static final float DRAWER_MAX_FRACTION = 0.82f;

    /* motion (v2 L8) */
    public static final int MOTION_FAST_MS = 180;
    public static final int MOTION_STANDARD_MS = 200;
    public static final int MOTION_SLOW_MS = 240;
}
