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
 * Xtel item 10: the 20dp ghost glyph of the top bar, drawn left of the magnifier while Ghost Mode
 * is on. It is a small shape of its own, so the app needs no new image file and the glyph follows
 * the brand pink in both the light and the dark theme.
 *
 * <p>The drawable is centred in its bounds at exactly 20dp, so the button around it can be as large
 * as a touch target (44dp) without drawing a larger ghost.</p>
 */
public class XtelGhostGlyph extends Drawable {

    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path path = new Path();
    private final int sizePx;
    private int alpha = 255;

    public XtelGhostGlyph(Context context) {
        paint.setColor(0xffe91e78);
        sizePx = AndroidUtilities.dp(20);
    }

    @Override
    public void draw(Canvas canvas) {
        final Rect bounds = getBounds();
        final float size = Math.min(sizePx, Math.min(bounds.width(), bounds.height()));
        if (size <= 0) {
            return;
        }
        final float left = bounds.exactCenterX() - size / 2f;
        final float top = bounds.exactCenterY() - size / 2f;
        final float right = left + size;
        final float bottom = top + size;
        final float radius = size * 0.5f;

        path.rewind();
        // a rounded head, straight sides and a wavy skirt at the bottom
        path.addCircle(left + radius, top + radius, radius, Path.Direction.CW);
        path.addRect(left, top + radius, right, bottom - size * 0.2f, Path.Direction.CW);
        path.moveTo(left, bottom - size * 0.2f);
        path.quadTo(left + size * 0.25f, bottom, left + size * 0.5f, bottom - size * 0.12f);
        path.quadTo(left + size * 0.75f, bottom - size * 0.24f, right, bottom - size * 0.2f);
        path.close();

        paint.setAlpha(alpha);
        paint.setColor(0xffe91e78);
        canvas.drawPath(path, paint);

        // two eyes, so the shape reads as a ghost and not a blob
        paint.setColor(0xffffffff);
        canvas.drawCircle(left + size * 0.36f, top + size * 0.42f, size * 0.1f, paint);
        canvas.drawCircle(left + size * 0.64f, top + size * 0.42f, size * 0.1f, paint);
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
