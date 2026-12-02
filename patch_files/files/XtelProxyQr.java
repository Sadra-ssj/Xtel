package org.telegram.ui.Components;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.text.TextUtils;

import org.telegram.messenger.AndroidUtilities;

/** Strict parser shared by the welcome splash and the proxy settings QR scanner. */
public final class XtelProxyQr {

    private XtelProxyQr() {
    }

    /**
     * Accepts only Telegram proxy deep links or t.me/telegram.me proxy links.
     * Returns false for unrelated or malformed QR payloads.
     */
    public static boolean handle(Activity activity, String payload) {
        if (activity == null || activity.isFinishing() || activity.isDestroyed() || TextUtils.isEmpty(payload)) {
            return false;
        }

        final Uri scanned = Uri.parse(payload.trim());
        final String scheme = scanned.getScheme();
        final String host = scanned.getHost();
        final String query = scanned.getEncodedQuery();

        if (TextUtils.isEmpty(query)) {
            return false;
        }

        String kind = null;
        if ("tg".equalsIgnoreCase(scheme)) {
            kind = host;
        } else if (("https".equalsIgnoreCase(scheme) || "http".equalsIgnoreCase(scheme))
                && ("t.me".equalsIgnoreCase(host) || "telegram.me".equalsIgnoreCase(host))) {
            if (!scanned.getPathSegments().isEmpty()) {
                kind = scanned.getPathSegments().get(0);
            }
        }

        if (!("proxy".equalsIgnoreCase(kind)
                || "socks".equalsIgnoreCase(kind)
                || "webproxy".equalsIgnoreCase(kind))) {
            return false;
        }

        final Uri proxyUri = Uri.parse("tg://" + kind.toLowerCase(java.util.Locale.US) + "?" + query);
        AndroidUtilities.handleProxyIntent(activity, new Intent(Intent.ACTION_VIEW, proxyUri), true);
        return true;
    }
}
