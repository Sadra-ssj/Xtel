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

/** Small theme-aware eye glyph used by the independent chat-preview action. */
public final class XtelPreviewGlyph extends Drawable {
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path eye = new Path();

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
        final float halfW = Math.min(bounds.width(), bounds.height()) * 0.39f;
        final float halfH = halfW * 0.58f;
        paint.setColor(Theme.getColor(Theme.key_actionBarDefaultIcon));
        paint.setStrokeWidth(Math.max(AndroidUtilities.dp(1.5f), AndroidUtilities.dp(1.7f)));
        paint.setStrokeCap(Paint.Cap.ROUND);
        paint.setStrokeJoin(Paint.Join.ROUND);
        paint.setStyle(Paint.Style.STROKE);
        eye.reset();
        eye.moveTo(cx - halfW, cy);
        eye.cubicTo(cx - halfW * 0.48f, cy - halfH * 1.25f, cx + halfW * 0.48f, cy - halfH * 1.25f, cx + halfW, cy);
        eye.cubicTo(cx + halfW * 0.48f, cy + halfH * 1.25f, cx - halfW * 0.48f, cy + halfH * 1.25f, cx - halfW, cy);
        canvas.drawPath(eye, paint);
        paint.setStyle(Paint.Style.FILL);
        canvas.drawCircle(cx, cy, halfH * 0.42f, paint);
    }

    @Override
    public void setAlpha(int alpha) {
        paint.setAlpha(alpha);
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
