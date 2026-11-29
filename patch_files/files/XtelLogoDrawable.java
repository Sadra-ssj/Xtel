package org.telegram.ui.Components;

import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;

import org.telegram.messenger.AndroidUtilities;

/**
 * The Xtel wordmark: a large "X" followed by "tel" at half the size of the X, on the same baseline,
 * set in Special Elite (Apache License 2.0, see assets/fonts/special_elite.ttf).
 * It is drawn in white so the existing color filters of the logo spots (MULTIPLY) tint it like the old logo.
 */
public class XtelLogoDrawable extends Drawable {

    private static final float SMALL_RATIO = 0.5f;
    private static final float HEIGHT_FILL = 0.92f;
    private static final float REF_SIZE = 100f;

    private final Paint bigPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG);
    private final Paint smallPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG);
    private final Rect textBounds = new Rect();

    public XtelLogoDrawable() {
        Typeface face;
        try {
            face = AndroidUtilities.getTypeface("fonts/special_elite.ttf");
        } catch (Throwable t) {
            face = null;
        }
        if (face == null) {
            face = Typeface.DEFAULT_BOLD;
        }
        bigPaint.setTypeface(face);
        smallPaint.setTypeface(face);
        bigPaint.setColor(0xFFFFFFFF);
        smallPaint.setColor(0xFFFFFFFF);
    }

    /** Cap height of the X and the full width of "Xtel", both measured at REF_SIZE. */
    private float[] measureReference() {
        bigPaint.setTextSize(REF_SIZE);
        smallPaint.setTextSize(REF_SIZE * SMALL_RATIO);
        bigPaint.getTextBounds("X", 0, 1, textBounds);
        float cap = Math.max(1f, textBounds.height());
        float width = bigPaint.measureText("X") + smallPaint.measureText("tel");
        return new float[]{cap, width};
    }

    @Override
    public int getIntrinsicHeight() {
        return AndroidUtilities.dp(24);
    }

    @Override
    public int getIntrinsicWidth() {
        float[] ref = measureReference();
        float scale = getIntrinsicHeight() * HEIGHT_FILL / ref[0];
        return (int) Math.ceil(ref[1] * scale) + AndroidUtilities.dp(2);
    }

    @Override
    public void draw(@NonNull Canvas canvas) {
        Rect b = getBounds();
        if (b.isEmpty()) {
            return;
        }
        float[] ref = measureReference();
        float scale = Math.min(b.height() * HEIGHT_FILL / ref[0], b.width() / ref[1]);
        float bigSize = REF_SIZE * scale;
        bigPaint.setTextSize(bigSize);
        smallPaint.setTextSize(bigSize * SMALL_RATIO);

        float cap = ref[0] * scale;
        float totalWidth = ref[1] * scale;
        float left = b.left + (b.width() - totalWidth) / 2f;
        float baseline = b.top + (b.height() + cap) / 2f;

        canvas.drawText("X", left, baseline, bigPaint);
        canvas.drawText("tel", left + bigPaint.measureText("X"), baseline, smallPaint);
    }

    @Override
    public void setAlpha(int alpha) {
        bigPaint.setAlpha(alpha);
        smallPaint.setAlpha(alpha);
        invalidateSelf();
    }

    @Override
    public void setColorFilter(@Nullable ColorFilter colorFilter) {
        bigPaint.setColorFilter(colorFilter);
        smallPaint.setColorFilter(colorFilter);
        invalidateSelf();
    }

    @Override
    public int getOpacity() {
        return PixelFormat.TRANSLUCENT;
    }
}
