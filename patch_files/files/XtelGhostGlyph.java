package org.telegram.ui.Components;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.drawable.Drawable;

import org.telegram.messenger.AndroidUtilities;

/**
 * Xtel item 10: the Ghost Mode glyph in the top bar.
 *
 * <p>Drawn as a small white sheet-ghost (rounded head, soft body, wavy hem). The two oval eyes are
 * the only state signal: pink ({@code #E91E78}) while Ghost Mode is on, black while it is off. A tap
 * on the surrounding button flips the mode and calls {@link #setActive(boolean)}. Whether the glyph
 * is shown at all is controlled by {@code XtelSettings.showGhostIcon()} from Xtel Settings and from
 * the chats three-dot menu; when that flag is off the host hides the button completely.</p>
 */
public class XtelGhostGlyph extends Drawable {

    private static final int PINK = 0xffe91e78;
    private static final int EYE_OFF = 0xFF1A1A1A;

    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path body = new Path();
    private final RectF oval = new RectF();
    private final int sizePx;
    private int alpha = 255;
    private boolean active;

    public XtelGhostGlyph(Context context) {
        sizePx = AndroidUtilities.dp(22);
    }

    /** pink eyes while Ghost Mode is on, black eyes while it is off */
    public void setActive(boolean active) {
        if (this.active != active) {
            this.active = active;
            invalidateSelf();
        }
    }

    public boolean isActive() {
        return active;
    }

    @Override
    public int getIntrinsicWidth() {
        return sizePx;
    }

    @Override
    public int getIntrinsicHeight() {
        return sizePx;
    }

    @Override
    public void draw(Canvas canvas) {
        final Rect bounds = getBounds();
        final float size = Math.min(sizePx, Math.min(bounds.width(), bounds.height()));
        if (size <= 0) {
            return;
        }
        final float cx = bounds.exactCenterX();
        final float cy = bounds.exactCenterY();

        // soft outer halo so the white body stays readable on a light bar
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(active ? PINK : 0xFF000000);
        paint.setAlpha((int) (alpha * (active ? 0.14f : 0.08f)));
        canvas.drawCircle(cx, cy, size * 0.48f, paint);

        // white sheet-ghost body (inspired by a classic rounded ghost, not a pixel copy)
        final float w = size * 0.72f;
        final float h = size * 0.78f;
        final float left = cx - w / 2f;
        final float top = cy - h / 2f + size * 0.02f;
        final float right = left + w;
        final float bottom = top + h;
        final float headR = w * 0.48f;

        body.rewind();
        // head + upper body
        body.addCircle(cx, top + headR, headR, Path.Direction.CW);
        body.addRect(left, top + headR * 0.85f, right, bottom - h * 0.18f, Path.Direction.CW);
        // wavy hem (three soft lobes)
        body.moveTo(left, bottom - h * 0.18f);
        body.quadTo(left + w * 0.17f, bottom + h * 0.02f, left + w * 0.34f, bottom - h * 0.10f);
        body.quadTo(left + w * 0.50f, bottom - h * 0.22f, left + w * 0.66f, bottom - h * 0.10f);
        body.quadTo(left + w * 0.83f, bottom + h * 0.02f, right, bottom - h * 0.18f);
        body.close();

        paint.setColor(0xFFFFFFFF);
        paint.setAlpha(alpha);
        canvas.drawPath(body, paint);

        // subtle inner edge so the body does not melt into a pure-white bar
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(Math.max(1f, size * 0.03f));
        paint.setColor(0xFF000000);
        paint.setAlpha((int) (alpha * 0.10f));
        canvas.drawPath(body, paint);
        paint.setStyle(Paint.Style.FILL);

        // oval eyes - the only active/inactive signal
        final float eyeW = w * 0.16f;
        final float eyeH = w * 0.20f;
        final float eyeY = cy - h * 0.08f;
        final float eyeGap = w * 0.18f;

        paint.setColor(active ? PINK : EYE_OFF);
        paint.setAlpha(alpha);

        oval.set(cx - eyeGap - eyeW / 2f, eyeY - eyeH / 2f, cx - eyeGap + eyeW / 2f, eyeY + eyeH / 2f);
        canvas.drawOval(oval, paint);
        oval.set(cx + eyeGap - eyeW / 2f, eyeY - eyeH / 2f, cx + eyeGap + eyeW / 2f, eyeY + eyeH / 2f);
        canvas.drawOval(oval, paint);
    }

    @Override
    public void setAlpha(int alpha) {
        this.alpha = alpha;
        invalidateSelf();
    }

    @Override
    public void setColorFilter(ColorFilter colorFilter) {
    }

    @Override
    public int getOpacity() {
        return PixelFormat.TRANSLUCENT;
    }
}
