package org.telegram.ui.Components;

import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Shader;
import android.os.SystemClock;
import android.graphics.drawable.Drawable;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;

import org.telegram.messenger.AndroidUtilities;

/**
 * Xtel status glyph for the top bar. The title always stays "Xtel", so connection state is shown by this
 * small drawable to the right of the wordmark:
 * <ul>
 *     <li>{@link #MODE_SPINNER} — eight colored dots on a ring that turns while their trail pulses. It is
 *     drawn in brand colors (pink, magenta, violet, soft blue) so it stays visible on the white bar.
 *     The animation clock comes from {@link SystemClock}, and the drawable asks its host view to redraw
 *     itself, so it cannot leak an animator when the overlay changes.</li>
 *     <li>{@link #MODE_PROXY_SHIELD} — a pink shield with a white lock, used while connecting to a proxy.</li>
 * </ul>
 */
public class XtelStatusDrawable extends Drawable {

    public static final int MODE_SPINNER = 0;
    public static final int MODE_PROXY_SHIELD = 1;

    private static final int DOTS = 8;
    private static final long PERIOD_MS = 1200L;

    private static final int[] DOT_COLORS = {
            0xffe91e78, 0xfff4529a, 0xffb25cff, 0xffd1146a,
            0xfff4529a, 0xff8a7bff, 0xffff7ab0, 0xffe91e78
    };

    private final int mode;
    private final long startTime = SystemClock.uptimeMillis();

    private final Paint dotPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint shieldPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint lockPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path shieldPath = new Path();
    private final RectF shieldRect = new RectF();

    private int baseAlpha = 255;

    private XtelStatusDrawable(int mode) {
        this.mode = mode;
        lockPaint.setStyle(Paint.Style.STROKE);
        lockPaint.setStrokeCap(Paint.Cap.ROUND);
        lockPaint.setColor(0xffffffff);
    }

    public static XtelStatusDrawable spinner() {
        return new XtelStatusDrawable(MODE_SPINNER);
    }

    public static XtelStatusDrawable proxyShield() {
        return new XtelStatusDrawable(MODE_PROXY_SHIELD);
    }

    @Override
    public int getIntrinsicWidth() {
        return AndroidUtilities.dp(20);
    }

    @Override
    public int getIntrinsicHeight() {
        return AndroidUtilities.dp(20);
    }

    @Override
    public void draw(@NonNull Canvas canvas) {
        final Rect bounds = getBounds();
        if (bounds.isEmpty() || baseAlpha == 0) {
            return;
        }
        final float cx = bounds.exactCenterX();
        final float cy = bounds.exactCenterY();
        final float size = Math.min(bounds.width(), bounds.height());
        if (mode == MODE_PROXY_SHIELD) {
            drawShield(canvas, cx, cy, size);
            return;
        }
        drawSpinner(canvas, cx, cy, size);
        // The overlay text is set again on every state change; repainting from here keeps the ring moving
        // without owning a ValueAnimator, and stops by itself once the view is detached.
        invalidateSelf();
    }

    private void drawSpinner(Canvas canvas, float cx, float cy, float size) {
        final float progress = ((SystemClock.uptimeMillis() - startTime) % PERIOD_MS) / (float) PERIOD_MS;
        final float rotation = progress * (float) Math.PI * 2f;
        final float ring = size * 0.30f;
        final float dotRadius = Math.max(AndroidUtilities.dp(1.1f), size * 0.085f);
        final int head = (int) (progress * DOTS) % DOTS;
        for (int i = 0; i < DOTS; i++) {
            final double angle = Math.PI * 2 * i / DOTS - Math.PI / 2 + rotation;
            final float dx = (float) Math.cos(angle) * ring;
            final float dy = (float) Math.sin(angle) * ring;
            final int trail = (head - i + DOTS) % DOTS;
            final float weight = 1f - trail / (float) DOTS;
            final float alpha = 0.30f + 0.70f * weight;
            dotPaint.setColor(DOT_COLORS[i % DOT_COLORS.length]);
            dotPaint.setAlpha((int) (baseAlpha * alpha));
            canvas.drawCircle(cx + dx, cy + dy, dotRadius * (0.72f + 0.28f * weight), dotPaint);
        }
    }

    private void drawShield(Canvas canvas, float cx, float cy, float size) {
        final float halfWidth = size * 0.34f;
        final float top = cy - size * 0.40f;
        final float shoulder = cy + size * 0.02f;
        final float bottom = cy + size * 0.46f;
        shieldPath.reset();
        shieldPath.moveTo(cx - halfWidth, top + size * 0.08f);
        shieldPath.quadTo(cx, top - size * 0.10f, cx + halfWidth, top + size * 0.08f);
        shieldPath.lineTo(cx + halfWidth, shoulder);
        shieldPath.quadTo(cx + halfWidth, bottom - size * 0.02f, cx, bottom);
        shieldPath.quadTo(cx - halfWidth, bottom - size * 0.02f, cx - halfWidth, shoulder);
        shieldPath.close();

        shieldPaint.setShader(new LinearGradient(
                cx - halfWidth, top, cx + halfWidth, bottom,
                0xfff4529a, 0xffd1146a, Shader.TileMode.CLAMP));
        shieldPaint.setAlpha(baseAlpha);
        canvas.drawPath(shieldPath, shieldPaint);
        shieldPaint.setShader(null);

        // a small white lock: shackle + body, centered in the shield
        final float lockWidth = size * 0.26f;
        final float lockHeight = size * 0.22f;
        final float lockTop = cy - size * 0.06f;
        shieldRect.set(cx - lockWidth / 2f, lockTop, cx + lockWidth / 2f, lockTop + lockHeight);
        lockPaint.setStrokeWidth(Math.max(AndroidUtilities.dp(1f), size * 0.07f));
        lockPaint.setAlpha(baseAlpha);
        canvas.drawArc(
                cx - lockWidth * 0.32f, lockTop - lockHeight * 0.75f,
                cx + lockWidth * 0.32f, lockTop + lockHeight * 0.30f,
                180f, 180f, false, lockPaint);
        canvas.drawRoundRect(shieldRect, size * 0.05f, size * 0.05f, lockPaint);
    }

    @Override
    public void setAlpha(int alpha) {
        baseAlpha = alpha;
        invalidateSelf();
    }

    @Override
    public void setColorFilter(@Nullable ColorFilter colorFilter) {
        dotPaint.setColorFilter(colorFilter);
        shieldPaint.setColorFilter(colorFilter);
        lockPaint.setColorFilter(colorFilter);
        invalidateSelf();
    }

    @Override
    public int getOpacity() {
        return PixelFormat.TRANSLUCENT;
    }
}
