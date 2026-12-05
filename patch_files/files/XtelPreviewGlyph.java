package org.telegram.ui.Components;

import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.ui.ActionBar.Theme;

/**
 * Xtel item 4: the quiet eye at the end of a chat row.
 *
 * <p>It is drawn as a thin almond outline with a small filled iris - no thick strokes and no black
 * fill - in the secondary text colour, and turns to the brand pink while the row is pressed. The
 * touch area is larger than the drawing (see {@code XtelChatsScreen.LIST_EYE_TOUCH_DP}), so the row
 * can be light and still easy to hit.</p>
 */
public final class XtelPreviewGlyph extends Drawable {

    /** the brand pink, used while the row is pressed */
    private static final int PINK = 0xffe91e78;

    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path eye = new Path();
    private int alpha = 255;
    private boolean active;

    /** true while the row is pressed: the eye turns brand pink */
    public void setActive(boolean active) {
        if (this.active != active) {
            this.active = active;
            invalidateSelf();
        }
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
        if (bounds.isEmpty()) {
            return;
        }
        final float cx = bounds.exactCenterX();
        final float cy = bounds.exactCenterY();
        final float halfW = Math.min(bounds.width(), bounds.height()) * 0.38f;
        final float halfH = halfW * 0.56f;

        paint.setColor(active ? PINK : Theme.getColor(Theme.key_dialogTextGray3));
        paint.setAlpha(alpha);
        paint.setStrokeWidth(Math.max(AndroidUtilities.dp(1.2f), AndroidUtilities.dp(1.4f)));
        paint.setStrokeCap(Paint.Cap.ROUND);
        paint.setStrokeJoin(Paint.Join.ROUND);
        paint.setStyle(Paint.Style.STROKE);

        eye.rewind();
        eye.moveTo(cx - halfW, cy);
        eye.quadTo(cx - halfW * 0.5f, cy - halfH * 1.15f, cx, cy - halfH);
        eye.quadTo(cx + halfW * 0.5f, cy - halfH * 1.15f, cx + halfW, cy);
        eye.quadTo(cx + halfW * 0.5f, cy + halfH * 1.15f, cx, cy + halfH);
        eye.quadTo(cx - halfW * 0.5f, cy + halfH * 1.15f, cx - halfW, cy);
        canvas.drawPath(eye, paint);

        paint.setStyle(Paint.Style.FILL);
        canvas.drawCircle(cx, cy, halfH * 0.46f, paint);
    }

    @Override
    public void setAlpha(int alpha) {
        this.alpha = alpha;
        invalidateSelf();
    }

    @Override
    public void setColorFilter(@Nullable ColorFilter colorFilter) {
        paint.setColorFilter(colorFilter);
        invalidateSelf();
    }

    @Override
    public int getOpacity() {
        return PixelFormat.TRANSLUCENT;
    }
}
