package org.telegram.ui.Components;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;

import org.telegram.messenger.AndroidUtilities;

/**
 * Xtel item 10: the Ghost Mode badge of the top bar, drawn 96dp from the right edge while Ghost Mode
 * is on.
 *
 * <p>It is a small pink disc with a white ghost on it, so the state is readable at a glance on a
 * white or a dark bar and it can never be mistaken for the magnifier. The drawable is centred in its
 * bounds at exactly 20dp, so the button around it can be as large as a touch target (40dp) without
 * drawing a larger badge.</p>
 */
public class XtelGhostGlyph extends Drawable {

    private static final int PINK = 0xffe91e78;

    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path path = new Path();
    private final int sizePx;
    private int alpha = 255;
    private boolean active;

    public XtelGhostGlyph(Context context) {
        sizePx = AndroidUtilities.dp(20);
    }

    /** pink eyes while Ghost Mode is on, black eyes while it is off */
    public void setActive(boolean active) {
        if (this.active != active) {
            this.active = active;
            invalidateSelf();
        }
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
        final float radius = size / 2f;

        // the disc: a soft pink ring first, so the badge sits lightly on the bar, then the disc itself
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(PINK);
        paint.setAlpha((int) (alpha * 0.16f));
        canvas.drawCircle(cx, cy, radius, paint);
        paint.setAlpha(alpha);
        canvas.drawCircle(cx, cy, radius * 0.84f, paint);

        // a white ghost inside the disc: rounded head, straight sides, a wavy skirt
        final float g = size * 0.52f;
        final float left = cx - g / 2f;
        final float top = cy - g / 2f + g * 0.04f;
        final float right = left + g;
        final float bottom = top + g;
        path.rewind();
        path.addCircle(left + g / 2f, top + g / 2f, g / 2f, Path.Direction.CW);
        path.addRect(left, top + g / 2f, right, bottom - g * 0.2f, Path.Direction.CW);
        path.moveTo(left, bottom - g * 0.2f);
        path.quadTo(left + g * 0.25f, bottom, left + g * 0.5f, bottom - g * 0.12f);
        path.quadTo(left + g * 0.75f, bottom - g * 0.24f, right, bottom - g * 0.2f);
        path.close();
        paint.setColor(0xFFFFFFFF);
        paint.setAlpha(alpha);
        canvas.drawPath(path, paint);

        // two eyes inside the white shape: pink while Ghost Mode is on, black while it is off
        paint.setColor(active ? PINK : 0xFF000000);
        paint.setAlpha(alpha);
        canvas.drawCircle(cx - g * 0.17f, cy - g * 0.06f, g * 0.075f, paint);
        canvas.drawCircle(cx + g * 0.17f, cy - g * 0.06f, g * 0.075f, paint);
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
