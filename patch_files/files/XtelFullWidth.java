package org.telegram.ui.Components;

import android.content.SharedPreferences;

import org.telegram.messenger.MessagesController;
import org.telegram.messenger.NotificationCenter;

/**
 * Xtel item 9: one full-width bubble for every message type.
 *
 * Off by default: when off, nothing in the chat changes. When on, text, captions, link previews,
 * files, photos and videos take the whole row width, so every bubble in a chat is the same width
 * and reaches the page edges. The switch lives in Xtel Settings and is stored on the device only.
 */
public final class XtelFullWidth {

    private static final String KEY = "xtel_full_width";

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
}
