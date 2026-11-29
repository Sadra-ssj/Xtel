package org.telegram.ui.Components;

import android.animation.ObjectAnimator;
import android.animation.AnimatorSet;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.graphics.Typeface;
import android.net.Uri;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.animation.DecelerateInterpolator;
import android.view.animation.OvershootInterpolator;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.TextView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.CameraScanActivity;

/** 
 * The Xtel welcome splash: the wordmark and "Welcome to Xtel" fade and rise in, hold for a moment,
 * then fade out and reveal the intro pages behind. It draws nothing after it hides itself.
 *
 * A small "Scan QR Code" entry sits at the top so a proxy can be added straight from the welcome
 * page (item 2 of the request), reusing the same t.me/proxy / tg://proxy handling as the proxy
 * settings screen.
 */
public class XtelWelcomeView extends FrameLayout {

    private static final int PINK = 0xFFE91E78;

    private final ImageView logoView;
    private final TextView welcomeView;
    private final TextView scanQrView;
    private boolean started;

    public XtelWelcomeView(Context context) {
        super(context);

        setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));

        scanQrView = new TextView(context);
        scanQrView.setText("Scan QR Code");
        scanQrView.setTextColor(PINK);
        scanQrView.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 13);
        scanQrView.setTypeface(Typeface.DEFAULT_BOLD);
        scanQrView.setGravity(Gravity.CENTER);
        scanQrView.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(8), AndroidUtilities.dp(12), AndroidUtilities.dp(8));
        scanQrView.setOnClickListener(v -> scanProxyQr(context));
        addView(scanQrView, LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, Gravity.TOP | Gravity.CENTER_HORIZONTAL, 0, 12, 0, 0));

        logoView = new ImageView(context);
        logoView.setImageDrawable(new XtelLogoDrawable());
        logoView.setColorFilter(PINK);
        addView(logoView, LayoutHelper.createFrame(230, 70, Gravity.CENTER_HORIZONTAL | Gravity.CENTER_VERTICAL, 0, -46, 0, 0));

        welcomeView = new TextView(context);
        welcomeView.setText("Welcome to Xtel");
        welcomeView.setTextColor(PINK);
        welcomeView.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 22);
        welcomeView.setTypeface(Typeface.DEFAULT_BOLD);
        welcomeView.setGravity(Gravity.CENTER);
        welcomeView.setSingleLine(true);
        addView(welcomeView, LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, Gravity.CENTER_HORIZONTAL | Gravity.CENTER_VERTICAL, 0, 34, 0, 0));

        // let the user dismiss the splash early by tapping the empty area
        setOnTouchListener((v, ev) -> {
            if (ev.getAction() == MotionEvent.ACTION_UP) {
                hideSelf();
            }
            return true;
        });
        scanQrView.setOnTouchListener((v, ev) -> false);
    }

    private void scanProxyQr(Context context) {
        if (!(context instanceof Activity)) {
            return;
        }
        final Activity activity = (Activity) context;
        CameraScanActivity.showAsSheet(activity, false, CameraScanActivity.TYPE_QR, new CameraScanActivity.CameraScanActivityDelegate() {
            @Override
            public void didFindQr(String text) {
                if (activity.isFinishing() || TextUtils.isEmpty(text)) {
                    return;
                }
                String link = text.trim();
                int q = link.indexOf('?');
                if (q < 0) {
                    return;
                }
                String lower = link.toLowerCase();
                String kind = lower.contains("socks") ? "socks" : (lower.contains("webproxy") ? "webproxy" : "proxy");
                Uri uri = Uri.parse("tg://" + kind + "?" + link.substring(q + 1));
                AndroidUtilities.handleProxyIntent(activity, new Intent(Intent.ACTION_VIEW, uri), true);
                hideSelf();
            }
        });
    }

    @Override
    protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        if (started) {
            return;
        }
        started = true;

        logoView.setAlpha(0f);
        logoView.setScaleX(0.78f);
        logoView.setScaleY(0.78f);
        logoView.setTranslationY(AndroidUtilities.dp(16));

        welcomeView.setAlpha(0f);
        welcomeView.setTranslationY(AndroidUtilities.dp(14));

        scanQrView.setAlpha(0f);
        scanQrView.setTranslationY(AndroidUtilities.dp(-8));

        AnimatorSet logoSet = new AnimatorSet();
        logoSet.playTogether(
                ObjectAnimator.ofFloat(logoView, View.ALPHA, 0f, 1f),
                ObjectAnimator.ofFloat(logoView, View.SCALE_X, 0.78f, 1f),
                ObjectAnimator.ofFloat(logoView, View.SCALE_Y, 0.78f, 1f),
                ObjectAnimator.ofFloat(logoView, View.TRANSLATION_Y, AndroidUtilities.dp(16), 0f)
        );
        logoSet.setDuration(560);
        logoSet.setInterpolator(new OvershootInterpolator(0.9f));

        AnimatorSet textSet = new AnimatorSet();
        textSet.playTogether(
                ObjectAnimator.ofFloat(welcomeView, View.ALPHA, 0f, 1f),
                ObjectAnimator.ofFloat(welcomeView, View.TRANSLATION_Y, AndroidUtilities.dp(14), 0f)
        );
        textSet.setDuration(440);
        textSet.setInterpolator(new DecelerateInterpolator());

        AnimatorSet scanSet = new AnimatorSet();
        scanSet.playTogether(
                ObjectAnimator.ofFloat(scanQrView, View.ALPHA, 0f, 1f),
                ObjectAnimator.ofFloat(scanQrView, View.TRANSLATION_Y, AndroidUtilities.dp(-8), 0f)
        );
        scanSet.setDuration(440);
        scanSet.setInterpolator(new DecelerateInterpolator());

        logoSet.start();
        welcomeView.postDelayed(textSet::start, 170);
        welcomeView.postDelayed(scanSet::start, 260);

        postDelayed(this::hideSelf, 4000);
    }

    private void hideSelf() {
        AnimatorSet out = new AnimatorSet();
        out.playTogether(
                ObjectAnimator.ofFloat(this, View.ALPHA, getAlpha(), 0f),
                ObjectAnimator.ofFloat(this, View.TRANSLATION_Y, 0f, -AndroidUtilities.dp(18))
        );
        out.setDuration(340);
        out.setInterpolator(new DecelerateInterpolator());
        out.start();

        this.postDelayed(() -> {
            setVisibility(View.GONE);
            if (getParent() instanceof FrameLayout) {
                ((FrameLayout) getParent()).removeView(this);
            }
        }, 380);
    }
}
