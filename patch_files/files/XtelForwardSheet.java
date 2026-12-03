package org.telegram.ui.Components;

import android.content.Context;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffColorFilter;
import android.text.Editable;
import android.text.InputType;
import android.text.TextUtils;
import android.text.TextWatcher;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.widget.HorizontalScrollView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.R;
import org.telegram.ui.ActionBar.BottomSheet;
import org.telegram.ui.ActionBar.Theme;

import java.util.ArrayList;
import java.util.Locale;

/**
 * Forwarding sheet: pick the chat folder to forward into before the chat list opens,
 * so a destination is a couple of taps away even with hundreds of chats.
 */
public class XtelForwardSheet extends BottomSheet {

    public interface Callback {
        void onFolderSelected(int folderId);
    }

    private final int currentAccount;
    private final Callback callback;
    private LinearLayout chipsLayout;
    private String query = "";

    public XtelForwardSheet(Context context, int account, Theme.ResourcesProvider resourcesProvider, Callback callback) {
        super(context, true, resourcesProvider);
        this.currentAccount = account;
        this.callback = callback;

        setBackgroundColor(Theme.getColor(Theme.key_dialogBackground, resourcesProvider));

        LinearLayout root = new LinearLayout(context);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(AndroidUtilities.dp(10), AndroidUtilities.dp(6), AndroidUtilities.dp(10), AndroidUtilities.dp(12));

        EditTextBoldCursor searchField = new EditTextBoldCursor(context);
        searchField.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
        searchField.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText, resourcesProvider));
        searchField.setHintColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText, resourcesProvider));
        searchField.setCursorColor(Theme.getColor(Theme.key_windowBackgroundWhiteInputFieldActivated, resourcesProvider));
        searchField.setHint(LocaleController.getString(R.string.XtelSendTo));
        searchField.setSingleLine(true);
        searchField.setInputType(InputType.TYPE_CLASS_TEXT);
        searchField.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(22), Theme.getColor(Theme.key_windowBackgroundGray, resourcesProvider)));
        searchField.setPadding(AndroidUtilities.dp(18), 0, AndroidUtilities.dp(18), 0);
        searchField.setGravity(Gravity.CENTER_VERTICAL);
        root.addView(searchField, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, 44, 0, 6, 0, 12));
        searchField.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {
            }

            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {
                query = s == null ? "" : s.toString().trim().toLowerCase(Locale.ROOT);
                rebuildChips();
            }

            @Override
            public void afterTextChanged(Editable s) {
            }
        });

        HorizontalScrollView scrollView = new HorizontalScrollView(context);
        scrollView.setHorizontalScrollBarEnabled(false);
        scrollView.setClipToPadding(false);
        chipsLayout = new LinearLayout(context);
        chipsLayout.setOrientation(LinearLayout.HORIZONTAL);
        scrollView.addView(chipsLayout, new HorizontalScrollView.LayoutParams(HorizontalScrollView.LayoutParams.WRAP_CONTENT, HorizontalScrollView.LayoutParams.WRAP_CONTENT));
        root.addView(scrollView, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));

        rebuildChips();

        containerView.addView(root, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));
    }

    private void rebuildChips() {
        if (chipsLayout == null) {
            return;
        }
        chipsLayout.removeAllViews();
        if (TextUtils.isEmpty(query)) {
            addChip(LocaleController.getString(R.string.FilterAllChats), 0, null);
        }
        ArrayList<MessagesController.DialogFilter> filters = MessagesController.getInstance(currentAccount).getDialogFilters();
        for (int a = 0; a < filters.size(); a++) {
            MessagesController.DialogFilter filter = filters.get(a);
            if (filter == null || filter.locked) {
                continue;
            }
            final String name = filter.name != null && filter.name.length() > 0 ? filter.name : LocaleController.getString(R.string.FilterAllChats);
            if (!TextUtils.isEmpty(query) && !name.toLowerCase(Locale.ROOT).contains(query)) {
                continue;
            }
            addChip(name, filter.id, filter);
        }
    }

    private void addChip(String name, final int folderId, MessagesController.DialogFilter filter) {
        final Context context = getContext();
        LinearLayout chip = new LinearLayout(context);
        chip.setOrientation(LinearLayout.VERTICAL);
        chip.setGravity(Gravity.CENTER);
        chip.setMinimumWidth(AndroidUtilities.dp(72));
        chip.setPadding(AndroidUtilities.dp(10), AndroidUtilities.dp(4), AndroidUtilities.dp(10), AndroidUtilities.dp(4));

        ImageView icon = new ImageView(context);
        icon.setScaleType(ImageView.ScaleType.CENTER);
        // Use the same semantic glyph family as the main folder tabs, including All Chats.
        icon.setImageResource(filter == null ? R.drawable.xtel_folder_all : XtelFolderIcons.iconFor(currentAccount, filter));
        icon.setColorFilter(new PorterDuffColorFilter(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText2), PorterDuff.Mode.SRC_IN));
        icon.setContentDescription(name);
        chip.addView(icon, LayoutHelper.createLinear(28, 28, Gravity.CENTER_HORIZONTAL));

        TextView textView = new TextView(context);
        textView.setText(name);
        textView.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
        textView.setSingleLine(true);
        textView.setEllipsize(TextUtils.TruncateAt.END);
        textView.setGravity(Gravity.CENTER);
        textView.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText2));
        chip.addView(textView, LayoutHelper.createLinear(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, Gravity.CENTER_HORIZONTAL, 0, 2, 0, 0));

        chip.setContentDescription(name);
        chip.setFocusable(true);
        chip.setOnClickListener(v -> {
            if (callback != null) {
                callback.onFolderSelected(folderId);
            }
            dismiss();
        });
        chipsLayout.addView(chip, LayoutHelper.createLinear(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, 0, 0, 4, 0));
    }
}
