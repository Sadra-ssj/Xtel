package org.telegram.ui.Components;

import android.content.Context;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.MessageObject;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.NotificationCenter;
import org.telegram.messenger.R;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.ChatActivity;

import java.util.ArrayList;

/**
 * Xtel item 19 helpers used from the chat header three-dot menu.
 *
 * <p>Favorites already toggle through {@code XtelChatFolders}. This class owns the two actions that
 * Telegram 13.4.x does not ship: add the open chat to an existing folder, and jump to the earliest
 * loaded message in the open chat.</p>
 */
public final class XtelChatHeaderActions {

    private XtelChatHeaderActions() {
    }

    /** Opens a compact picker of the account's non-default folders and adds {@code dialogId} to the chosen one. */
    public static void openAddToFolder(BaseFragment host, int account, long dialogId) {
        if (host == null || host.getParentActivity() == null || dialogId == 0) {
            return;
        }
        final MessagesController controller = MessagesController.getInstance(account);
        final ArrayList<MessagesController.DialogFilter> filters = controller.getDialogFilters();
        final ArrayList<MessagesController.DialogFilter> choices = new ArrayList<>();
        for (int i = 0; i < filters.size(); i++) {
            final MessagesController.DialogFilter filter = filters.get(i);
            if (filter == null || filter.isDefault()) {
                continue;
            }
            choices.add(filter);
        }
        if (choices.isEmpty()) {
            BulletinFactory.of(host).createSimpleBulletin(R.raw.error, "No folders yet").show();
            return;
        }

        final Context context = host.getParentActivity();
        final AlertDialog.Builder builder = new AlertDialog.Builder(context);
        builder.setTitle(LocaleController.getString(R.string.XtelAddToFolder));

        final LinearLayout linearLayout = new LinearLayout(context);
        linearLayout.setOrientation(LinearLayout.VERTICAL);
        final int pad = AndroidUtilities.dp(8);
        linearLayout.setPadding(pad, pad, pad, pad);

        final AlertDialog[] dialogRef = new AlertDialog[1];
        for (int i = 0; i < choices.size(); i++) {
            final MessagesController.DialogFilter filter = choices.get(i);
            final TextView row = new TextView(context);
            row.setText(filter.name != null ? filter.name : ("Folder " + filter.id));
            row.setTextSize(16);
            row.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            row.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(14), AndroidUtilities.dp(16), AndroidUtilities.dp(14));
            row.setBackground(Theme.getSelectorDrawable(true));
            row.setOnClickListener(v -> {
                addDialogToFilter(account, filter, dialogId);
                NotificationCenter.getInstance(account).postNotificationName(NotificationCenter.dialogFiltersUpdated);
                NotificationCenter.getInstance(account).postNotificationName(NotificationCenter.dialogsNeedReload);
                final String label = filter.name != null ? filter.name : "Folder";
                BulletinFactory.of(host).createSimpleBulletin(R.raw.contact_check, label).show();
                if (dialogRef[0] != null) {
                    dialogRef[0].dismiss();
                }
            });
            linearLayout.addView(row);
        }

        final ScrollView scrollView = new ScrollView(context);
        scrollView.addView(linearLayout);
        builder.setView(scrollView);
        builder.setNegativeButton(LocaleController.getString(R.string.Cancel), null);
        dialogRef[0] = builder.create();
        dialogRef[0].show();
    }

    private static void addDialogToFilter(int account, MessagesController.DialogFilter filter, long dialogId) {
        if (filter.alwaysShow == null) {
            filter.alwaysShow = new ArrayList<>();
        }
        if (!filter.alwaysShow.contains(dialogId)) {
            filter.alwaysShow.add(dialogId);
        }
        if (filter.neverShow != null) {
            filter.neverShow.remove(dialogId);
        }
        try {
            // Prefer Telegram's own save path when the tree exposes it
            MessagesController.getInstance(account).saveDialogFilters();
        } catch (Throwable ignore) {
            try {
                MessagesController.getInstance(account).markDialogsAsLoaded();
            } catch (Throwable ignored) {
            }
        }
    }

    /**
     * Scrolls the open {@link ChatActivity} to the earliest message currently in memory.
     */
    public static void goToFirstMessage(ChatActivity chat) {
        if (chat == null) {
            return;
        }
        final ArrayList<MessageObject> messages = chat.messages;
        if (messages == null || messages.isEmpty()) {
            BulletinFactory.of(chat).createSimpleBulletin(R.raw.error,
                    LocaleController.getString(R.string.XtelNoMessagesYet)).show();
            return;
        }
        MessageObject first = null;
        int firstId = Integer.MAX_VALUE;
        for (int i = 0; i < messages.size(); i++) {
            final MessageObject msg = messages.get(i);
            if (msg == null || msg.getId() <= 0) {
                continue;
            }
            if (msg.getId() < firstId) {
                firstId = msg.getId();
                first = msg;
            }
        }
        if (first == null) {
            BulletinFactory.of(chat).createSimpleBulletin(R.raw.error,
                    LocaleController.getString(R.string.XtelNoMessagesYet)).show();
            return;
        }
        try {
            chat.scrollToMessageId(firstId, 0, true, 0, true, 0);
        } catch (Throwable t) {
            BulletinFactory.of(chat).createSimpleBulletin(R.raw.error,
                    LocaleController.getString(R.string.XtelLoadingHistory)).show();
        }
    }
}
