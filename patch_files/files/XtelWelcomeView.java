package org.telegram.ui.Components;

import android.animation.Animator;
import android.animation.AnimatorListenerAdapter;
import android.animation.AnimatorSet;
import android.animation.ObjectAnimator;
import android.app.Activity;
import android.content.Context;
import android.graphics.Typeface;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.animation.DecelerateInterpolator;
import android.view.animation.OvershootInterpolator;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.TextView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.ui.CameraScanActivity;

/**
 * Xtel's branded welcome layer for the login flow.
 * Entrance/exit animators and the auto-dismiss callback are explicitly cancelled
 * when the layer is dismissed or detached, avoiding duplicate animations and stale callbacks.
 */
public class XtelWelcomeView extends FrameLayout {

    private static final int PINK = 0xFFE91E78;

    private final ImageView logoView;
    private final TextView welcomeView;
    private final TextView scanQrView;
    private final Runnable autoHide = this::hideSelf;

    private AnimatorSet entranceAnimator;
    private AnimatorSet exitAnimator;
    private boolean started;
    private boolean hiding;

    public XtelWelcomeView(Context context) {
        super(context);

        setBackgroundColor(org.telegram.ui.ActionBar.Theme.getColor(
                org.telegram.ui.ActionBar.Theme.key_windowBackgroundWhite
        ));

        scanQrView = new TextView(context);
        scanQrView.setText("Scan QR Code");
        scanQrView.setTextColor(PINK);
        scanQrView.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 13);
        scanQrView.setTypeface(Typeface.DEFAULT_BOLD);
        scanQrView.setGravity(Gravity.CENTER);
        scanQrView.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(8), AndroidUtilities.dp(12), AndroidUtilities.dp(8));
        scanQrView.setOnClickListener(v -> scanProxyQr(context));
        addView(scanQrView, LayoutHelper.createFrame(
                LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT,
                Gravity.TOP | Gravity.CENTER_HORIZONTAL, 0, 12, 0, 0
        ));

        logoView = new ImageView(context);
        logoView.setImageDrawable(new XtelLogoDrawable());
        logoView.setColorFilter(PINK);
        addView(logoView, LayoutHelper.createFrame(
                230, 70, Gravity.CENTER_HORIZONTAL | Gravity.CENTER_VERTICAL, 0, -46, 0, 0
        ));

        welcomeView = new TextView(context);
        welcomeView.setText("Welcome to Xtel");
        welcomeView.setTextColor(PINK);
        welcomeView.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 22);
        welcomeView.setTypeface(Typeface.DEFAULT_BOLD);
        welcomeView.setGravity(Gravity.CENTER);
        welcomeView.setSingleLine(true);
        addView(welcomeView, LayoutHelper.createFrame(
                LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT,
                Gravity.CENTER_HORIZONTAL | Gravity.CENTER_VERTICAL, 0, 34, 0, 0
        ));

        setOnTouchListener((v, event) -> {
            if (event.getAction() == MotionEvent.ACTION_UP) {
                hideSelf();
            }
            return true;
        });
    }

    private void scanProxyQr(Context context) {
        if (!(context instanceof Activity) || hiding) {
            return;
        }
        final Activity activity = (Activity) context;
        CameraScanActivity.showAsSheet(activity, false, CameraScanActivity.TYPE_QR,
                new CameraScanActivity.CameraScanActivityDelegate() {
                    @Override
                    public void didFindQr(String text) {
                        if (XtelProxyQr.handle(activity, text)) {
                            hideSelf();
                        }
                    }
                });
    }

    @Override
    protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        if (started || hiding) {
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

        ObjectAnimator logoAlpha = ObjectAnimator.ofFloat(logoView, View.ALPHA, 0f, 1f);
        ObjectAnimator logoScaleX = ObjectAnimator.ofFloat(logoView, View.SCALE_X, 0.78f, 1f);
        ObjectAnimator logoScaleY = ObjectAnimator.ofFloat(logoView, View.SCALE_Y, 0.78f, 1f);
        ObjectAnimator logoY = ObjectAnimator.ofFloat(logoView, View.TRANSLATION_Y, AndroidUtilities.dp(16), 0f);
        for (ObjectAnimator animator : new ObjectAnimator[]{logoAlpha, logoScaleX, logoScaleY, logoY}) {
            animator.setDuration(560);
        }
        logoScaleX.setInterpolator(new OvershootInterpolator(0.9f));
        logoScaleY.setInterpolator(new OvershootInterpolator(0.9f));
        logoAlpha.setInterpolator(new DecelerateInterpolator());
        logoY.setInterpolator(new DecelerateInterpolator());

        ObjectAnimator textAlpha = ObjectAnimator.ofFloat(welcomeView, View.ALPHA, 0f, 1f);
        ObjectAnimator textY = ObjectAnimator.ofFloat(welcomeView, View.TRANSLATION_Y, AndroidUtilities.dp(14), 0f);
        textAlpha.setDuration(440);
        textY.setDuration(440);
        textAlpha.setStartDelay(170);
        textY.setStartDelay(170);
        textAlpha.setInterpolator(new DecelerateInterpolator());
        textY.setInterpolator(new DecelerateInterpolator());

        ObjectAnimator scanAlpha = ObjectAnimator.ofFloat(scanQrView, View.ALPHA, 0f, 1f);
        ObjectAnimator scanY = ObjectAnimator.ofFloat(scanQrView, View.TRANSLATION_Y, AndroidUtilities.dp(-8), 0f);
        scanAlpha.setDuration(440);
        scanY.setDuration(440);
        scanAlpha.setStartDelay(260);
        scanY.setStartDelay(260);
        scanAlpha.setInterpolator(new DecelerateInterpolator());
        scanY.setInterpolator(new DecelerateInterpolator());

        entranceAnimator = new AnimatorSet();
        entranceAnimator.playTogether(
                logoAlpha, logoScaleX, logoScaleY, logoY,
                textAlpha, textY, scanAlpha, scanY
        );
        entranceAnimator.start();
        postDelayed(autoHide, 4000);
    }

    private void hideSelf() {
        if (hiding || getParent() == null || getVisibility() != View.VISIBLE) {
            return;
        }
        hiding = true;
        removeCallbacks(autoHide);
        if (entranceAnimator != null) {
            entranceAnimator.cancel();
            entranceAnimator = null;
        }
        logoView.animate().cancel();
        welcomeView.animate().cancel();
        scanQrView.animate().cancel();

        ObjectAnimator fade = ObjectAnimator.ofFloat(this, View.ALPHA, getAlpha(), 0f);
        ObjectAnimator rise = ObjectAnimator.ofFloat(this, View.TRANSLATION_Y, getTranslationY(), -AndroidUtilities.dp(18));
        exitAnimator = new AnimatorSet();
        exitAnimator.playTogether(fade, rise);
        exitAnimator.setDuration(340);
        exitAnimator.setInterpolator(new DecelerateInterpolator());
        exitAnimator.addListener(new AnimatorListenerAdapter() {
            @Override
            public void onAnimationEnd(Animator animation) {
                setVisibility(View.GONE);
                if (getParent() instanceof ViewGroup) {
                    ((ViewGroup) getParent()).removeView(XtelWelcomeView.this);
                }
            }
        });
        exitAnimator.start();
    }

    @Override
    protected void onDetachedFromWindow() {
        removeCallbacks(autoHide);
        if (entranceAnimator != null) {
            entranceAnimator.cancel();
            entranceAnimator = null;
        }
        if (exitAnimator != null && exitAnimator.isRunning()) {
            exitAnimator.cancel();
        }
        super.onDetachedFromWindow();
    }
}
