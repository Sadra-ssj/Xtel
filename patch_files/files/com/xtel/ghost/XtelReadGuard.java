package com.xtel.ghost;

import com.xtel.core.XtelSettings;

import java.util.concurrent.atomic.AtomicInteger;

/**
 * The single read-side-effect guard (v2 directive, section 9.1).
 *
 * <p>Read receipts, "read mentions", "read reactions", media-played, typing and online updates ask
 * this class before they leave the device. It says no while a preview is open (nested previews are
 * counted, so two windows cannot cancel each other) or while ghost mode is on for that account.</p>
 *
 * <p>Callers must pair the two calls in a try/finally; a leaked {@code enterPreview()} would silence
 * the client until restart.</p>
 */
public final class XtelReadGuard {

    private static final AtomicInteger previewDepth = new AtomicInteger();

    private XtelReadGuard() {
    }

    public static void enterPreview() {
        previewDepth.incrementAndGet();
    }

    public static void exitPreview() {
        final int depth = previewDepth.decrementAndGet();
        if (depth < 0) {
            // Defensive: an unmatched exit must never make the counter negative and look "active".
            previewDepth.set(0);
        }
    }

    /** true while any preview is open, regardless of account */
    public static boolean isPreviewActive() {
        return previewDepth.get() > 0;
    }

    /** True when no read-side-effect request may leave the device for this account. */
    public static boolean suppressed(int account) {
        return previewDepth.get() > 0 || XtelSettings.isGhost(account);
    }
}
