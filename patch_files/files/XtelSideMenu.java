package org.telegram.ui.Components;

import android.content.Context;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffColorFilter;
import android.os.Bundle;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.animation.DecelerateInterpolator;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.MessagesController;
import org.telegram.PhoneFormat.PhoneFormat;
import org.telegram.messenger.R;
import org.telegram.messenger.UserConfig;
import org.telegram.messenger.UserObject;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.CallLogActivity;
import org.telegram.ui.ChannelCreateActivity;
import org.telegram.ui.ChatActivity;
import org.telegram.ui.ContactsActivity;
import org.telegram.ui.FiltersSetupActivity;
import org.telegram.ui.GroupCreateActivity;
import org.telegram.ui.ProfileActivity;
import org.telegram.ui.SettingsActivity;
import org.telegram.ui.Wallet.WalletActivity;
import org.telegram.ui.XtelSettingsActivity;

/**
 * Xtel: a left side menu that slides in over the chat list. It is deliberately not a copy of any
 * other client: the panel is a single rounded sheet, the rows arrive one after another and every
 * glyph comes from the Xtel icon family.
 */
public class XtelSideMenu extends FrameLayout {

    public interface Listener {
        void onOpen(BaseFragment fragment);
    }

    private interface FragmentFactory {
        BaseFragment create();
    }

    private static final int PANEL_WIDTH_DP = 296;
    private static final int DIVIDER_COLOR = 0x1f888888;

    private final View scrim;
    private final FrameLayout panel;
    private final LinearLayout rows;
    private final Listener listener;
    private final int account;
    private final int textColor;
    private boolean closing;

    public static void show(ViewGroup parent, int account, Listener listener) {
        if (parent == null) {
            return;
        }
        final XtelSideMenu menu = new XtelSideMenu(parent.getContext(), account, listener);
        parent.addView(menu, new ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        menu.open();
    }

    public XtelSideMenu(Context context, int account, Listener listener) {
        super(context);
        this.account = account;
        this.listener = listener;
        textColor = Theme.getColor(Theme.key_windowBackgroundWhiteBlackText);

        scrim = new View(context);
        scrim.setAlpha(0f);
        scrim.setBackgroundColor(0x73000000);
        scrim.setOnClickListener(v -> close(null));
        addView(scrim, new ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        panel = new FrameLayout(context);
        panel.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(20), Theme.getColor(Theme.key_windowBackgroundWhite)));
        final FrameLayout.LayoutParams panelParams = new FrameLayout.LayoutParams(AndroidUtilities.dp(PANEL_WIDTH_DP), ViewGroup.LayoutParams.MATCH_PARENT);
        panelParams.gravity = Gravity.LEFT;
        addView(panel, panelParams);

        rows = new LinearLayout(context);
        rows.setOrientation(LinearLayout.VERTICAL);
        rows.setPadding(0, AndroidUtilities.dp(26), 0, AndroidUtilities.dp(14));
        panel.addView(rows, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.LEFT | Gravity.TOP));

        buildRows();
        setFocusableInTouchMode(true);
    }

    private void buildRows() {
        final Bundle profileArgs = new Bundle();
        profileArgs.putLong("user_id", UserConfig.getInstance(account).getClientUserId());

        addProfileHeader(profileArgs);
        if (MessagesController.getInstance(account).config.walletAvailable.get()) {
            addRow(R.drawable.ic_gram, R.string.XtelWallet, () -> new WalletActivity());
        }
        addDivider();
        addRow(R.drawable.xtel_folder_group, R.string.NewGroup, () -> new GroupCreateActivity(new Bundle()));
        addRow(R.drawable.xtel_folder_channel, R.string.NewChannel, () -> new ChannelCreateActivity(new Bundle()));
        addDivider();
        addRow(R.drawable.xtel_menu_contacts, R.string.Contacts, () -> new ContactsActivity(new Bundle()));
        addRow(R.drawable.xtel_folder_plain, R.string.XtelChatFoldersMenu, () -> new FiltersSetupActivity());
        addRow(R.drawable.xtel_folder_star, R.string.SavedMessages, () -> ChatActivity.of(UserConfig.getInstance(account).getClientUserId()));
        addRow(R.drawable.xtel_menu_call, R.string.Calls, () -> new CallLogActivity());
        addRow(R.drawable.xtel_menu_settings, R.string.XtelSettings, () -> new XtelSettingsActivity());
        addRow(R.drawable.xtel_menu_settings, R.string.Settings, () -> new SettingsActivity());
    }

    /** Profile photo, name and phone at the very top of the sheet, the way Plus shows the account. */
    private void addProfileHeader(Bundle profileArgs) {
        final Context context = getContext();
        final org.telegram.tgnet.TLRPC.User self = UserConfig.getInstance(account).getCurrentUser();
        final FrameLayout header = new FrameLayout(context);
        header.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector)));

        final AvatarDrawable avatarDrawable = new AvatarDrawable();
        final BackupImageView avatar = new BackupImageView(context);
        avatar.setRoundRadius(AndroidUtilities.dp(28));
        avatar.setLayerType(View.LAYER_TYPE_SOFTWARE, null);
        if (self != null) {
            avatarDrawable.setInfo(account, self);
            avatar.setForUserOrChat(self, avatarDrawable);
        }
        header.addView(avatar, LocaleController.isRTL
                ? LayoutHelper.createFrame(56, 56, Gravity.RIGHT | Gravity.CENTER_VERTICAL, 0, 0, 20, 0)
                : LayoutHelper.createFrame(56, 56, Gravity.LEFT | Gravity.CENTER_VERTICAL, 20, 0, 0, 0));

        final TextView name = new TextView(context);
        name.setText(self != null ? UserObject.getUserName(self) : "Xtel");
        name.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 17);
        name.setTextColor(textColor);
        name.setTypeface(AndroidUtilities.bold());
        name.setSingleLine(true);
        name.setGravity(LocaleController.isRTL ? Gravity.RIGHT : Gravity.LEFT);
        header.addView(name, LocaleController.isRTL
                ? LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, Gravity.RIGHT | Gravity.TOP, 20, 18, 88, 0)
                : LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, Gravity.LEFT | Gravity.TOP, 88, 18, 20, 0));

        String subtitle = "";
        if (self != null) {
            if (!android.text.TextUtils.isEmpty(self.username)) {
                subtitle = "@" + self.username;
            } else if (!android.text.TextUtils.isEmpty(self.phone)) {
                subtitle = PhoneFormat.getInstance().format("+" + self.phone);
            }
        }
        final TextView status = new TextView(context);
        status.setText(subtitle);
        status.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
        status.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
        status.setSingleLine(true);
        status.setGravity(LocaleController.isRTL ? Gravity.RIGHT : Gravity.LEFT);
        header.addView(status, LocaleController.isRTL
                ? LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, Gravity.RIGHT | Gravity.TOP, 20, 41, 88, 0)
                : LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, Gravity.LEFT | Gravity.TOP, 88, 41, 20, 0));

        header.setOnClickListener(v -> close(new ProfileActivity(profileArgs)));
        header.setAlpha(0f);
        header.setTranslationX(LocaleController.isRTL ? AndroidUtilities.dp(16) : -AndroidUtilities.dp(16));
        rows.addView(header, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, AndroidUtilities.dp(84)));
    }

    private void addRow(int iconRes, int textRes, FragmentFactory factory) {
        final Context context = getContext();
        final FrameLayout row = new FrameLayout(context);
        row.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector)));

        final ImageView icon = new ImageView(context);
        icon.setImageResource(iconRes);
        icon.setColorFilter(new PorterDuffColorFilter(textColor, PorterDuff.Mode.SRC_IN));
        row.addView(icon, LocaleController.isRTL
                ? LayoutHelper.createFrame(24, 24, Gravity.RIGHT | Gravity.CENTER_VERTICAL, 0, 0, 22, 0)
                : LayoutHelper.createFrame(24, 24, Gravity.LEFT | Gravity.CENTER_VERTICAL, 22, 0, 0, 0));

        final TextView title = new TextView(context);
        title.setText(LocaleController.getString(textRes));
        title.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
        title.setTextColor(textColor);
        title.setTypeface(AndroidUtilities.bold());
        title.setSingleLine(true);
        title.setGravity((LocaleController.isRTL ? Gravity.RIGHT : Gravity.LEFT) | Gravity.CENTER_VERTICAL);
        row.addView(title, LocaleController.isRTL
                ? LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, LayoutHelper.MATCH_PARENT, Gravity.RIGHT | Gravity.CENTER_VERTICAL, 22, 0, 62, 0)
                : LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, LayoutHelper.MATCH_PARENT, Gravity.LEFT | Gravity.CENTER_VERTICAL, 62, 0, 22, 0));

        row.setOnClickListener(v -> close(factory.create()));
        row.setAlpha(0f);
        row.setTranslationX(LocaleController.isRTL ? AndroidUtilities.dp(16) : -AndroidUtilities.dp(16));
        rows.addView(row, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, AndroidUtilities.dp(52)));
    }

    private void addDivider() {
        final View divider = new View(getContext());
        divider.setBackgroundColor(DIVIDER_COLOR);
        divider.setAlpha(0f);
        final LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, AndroidUtilities.dp(1));
        lp.setMargins(AndroidUtilities.dp(22), AndroidUtilities.dp(8), AndroidUtilities.dp(22), AndroidUtilities.dp(8));
        rows.addView(divider, lp);
    }

    @Override
    protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        requestFocus();
    }

    @Override
    public boolean dispatchKeyEvent(KeyEvent event) {
        if (event.getKeyCode() == KeyEvent.KEYCODE_BACK && event.getAction() == KeyEvent.ACTION_UP) {
            close(null);
            return true;
        }
        return super.dispatchKeyEvent(event);
    }

    private void open() {
        final int count = rows.getChildCount();
        for (int i = 0; i < count; i++) {
            final View row = rows.getChildAt(i);
            row.animate()
                    .alpha(1f)
                    .translationX(0f)
                    .setStartDelay(70 + i * 28)
                    .setDuration(240)
                    .setInterpolator(new DecelerateInterpolator())
                    .start();
        }
        scrim.animate().alpha(1f).setDuration(200).start();
        panel.setTranslationX(-AndroidUtilities.dp(PANEL_WIDTH_DP));
        panel.animate()
                .translationX(0f)
                .setDuration(280)
                .setInterpolator(new DecelerateInterpolator(1.6f))
                .start();
    }

    private void close(final BaseFragment fragment) {
        if (closing) {
            return;
        }
        closing = true;
        panel.animate()
                .translationX(-AndroidUtilities.dp(PANEL_WIDTH_DP))
                .setDuration(210)
                .setInterpolator(new DecelerateInterpolator())
                .start();
        scrim.animate().alpha(0f).setDuration(180).start();
        animate().alpha(0f).setDuration(220).withEndAction(() -> {
            if (getParent() instanceof ViewGroup) {
                ((ViewGroup) getParent()).removeView(XtelSideMenu.this);
            }
            if (fragment != null && listener != null) {
                listener.onOpen(fragment);
            }
        }).start();
    }
}
