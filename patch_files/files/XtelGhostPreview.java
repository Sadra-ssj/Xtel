package org.telegram.ui;

import android.content.DialogInterface;
import android.text.SpannableStringBuilder;
import android.text.Spanned;
import android.text.TextUtils;
import android.text.style.ForegroundColorSpan;
import android.view.Gravity;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ConnectionsManager;
import org.telegram.messenger.DialogObject;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.MessageObject;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.NotificationCenter;
import org.telegram.messenger.R;
import org.telegram.messenger.UserConfig;
import org.telegram.messenger.UserObject;
import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Components.LayoutHelper;

import java.util.ArrayList;
import java.util.Collections;

/**
 * Xtel item 5: Ghost Mode - a preview of up to 20 messages that never marks the chat as seen.
 *
 * <p>Tapping the unread badge of a chat row opens this read-only list of the last (up to) 20 messages
 * instead of the chat. Nothing here sends a read receipt or clears the unread counter: the messages come
 * from the local cache through Telegram's own loader, and the Seen state and the two ticks are only sent
 * once the chat itself is opened with the Open chat button (or the row is tapped normally).</p>
 *
 * <p>The sheet is released when a message arrives for another dialog or the load fails; the load is
 * cancelled through the class guid of this screen, so two previews never mix their messages.</p>
 */
public class XtelGhostPreview implements NotificationCenter.NotificationCenterDelegate {

    /** the preview shows at most the last 20 messages, so a long chat never loads its whole history */
    private static final int MAX_MESSAGES = 20;

    private final BaseFragment fragment;
    private final int currentAccount;
    private final long dialogId;
    private final int classGuid = ConnectionsManager.generateClassGuid();
    private boolean loading;

    private XtelGhostPreview(BaseFragment fragment, int currentAccount, long dialogId) {
        this.fragment = fragment;
        this.currentAccount = currentAccount;
        this.dialogId = dialogId;
    }

    public static void show(BaseFragment fragment, long dialogId) {
        if (fragment == null || dialogId == 0) {
            return;
        }
        new XtelGhostPreview(fragment, UserConfig.selectedAccount, dialogId).load();
    }

    private void load() {
        final NotificationCenter notificationCenter = NotificationCenter.getInstance(currentAccount);
        notificationCenter.addObserver(this, NotificationCenter.messagesDidLoad);
        notificationCenter.addObserver(this, NotificationCenter.loadingMessagesFailed);

        loading = true;
        AndroidUtilities.runOnUIThread(() -> {
            if (loading) {
                finish();
            }
        }, 4000);

        try {
            MessagesController.getInstance(currentAccount).loadMessages(dialogId, 0, false, MAX_MESSAGES,
                    0, 0, true, 0, classGuid, 2, 0, 0, 0, 0, 0, false);
        } catch (Exception e) {
            org.telegram.messenger.FileLog.e(e);
            finish();
        }
    }

    private void finish() {
        loading = false;
        final NotificationCenter notificationCenter = NotificationCenter.getInstance(currentAccount);
        notificationCenter.removeObserver(this, NotificationCenter.messagesDidLoad);
        notificationCenter.removeObserver(this, NotificationCenter.loadingMessagesFailed);
    }

    @Override
    public void didReceivedNotification(int id, int account, Object... args) {
        if (account != currentAccount || !loading) {
            return;
        }
        if (id == NotificationCenter.messagesDidLoad) {
            if (args.length < 11 || !(args[10] instanceof Integer) || (Integer) args[10] != classGuid) {
                return;
            }
            ArrayList<MessageObject> messages = null;
            if (args[2] instanceof ArrayList) {
                //noinspection unchecked
                messages = (ArrayList<MessageObject>) args[2];
            }
            finish();
            showPreview(messages);
        } else if (id == NotificationCenter.loadingMessagesFailed) {
            if (args.length > 0 && args[0] instanceof Integer && (Integer) args[0] == classGuid) {
                finish();
            }
        }
    }

    private CharSequence dialogName() {
        final MessagesController messagesController = MessagesController.getInstance(currentAccount);
        if (dialogId > 0) {
            TLRPC.User user = messagesController.getUser(dialogId);
            return user == null ? "" : UserObject.getUserName(user);
        }
        TLRPC.Chat chat = messagesController.getChat(-dialogId);
        return chat == null || chat.title == null ? "" : chat.title;
    }

    private CharSequence senderOf(MessageObject messageObject) {
        if (messageObject == null || messageObject.messageOwner == null || messageObject.messageOwner.from_id == null) {
            return "";
        }
        final long fromId = DialogObject.getPeerDialogId(messageObject.messageOwner.from_id);
        if (fromId == 0) {
            return "";
        }
        if (fromId == UserConfig.getInstance(currentAccount).getClientUserId()) {
            return LocaleController.getString(R.string.FromYou);
        }
        final MessagesController messagesController = MessagesController.getInstance(currentAccount);
        if (DialogObject.isUserDialog(fromId)) {
            TLRPC.User user = messagesController.getUser(fromId);
            return user == null ? "" : UserObject.getUserName(user);
        }
        TLRPC.Chat chat = messagesController.getChat(-fromId);
        return chat == null || chat.title == null ? "" : chat.title;
    }

    private void showPreview(ArrayList<MessageObject> loaded) {
        if (fragment.getParentActivity() == null) {
            return;
        }

        final ArrayList<MessageObject> messages = new ArrayList<>();
        if (loaded != null) {
            for (int a = 0; a < loaded.size(); a++) {
                MessageObject messageObject = loaded.get(a);
                if (messageObject != null && messageObject.messageOwner != null) {
                    messages.add(messageObject);
                }
            }
        }
        Collections.sort(messages, (m1, m2) -> {
            final long d1 = m1.messageOwner.date;
            final long d2 = m2.messageOwner.date;
            return d1 < d2 ? -1 : d1 > d2 ? 1 : 0;
        });
        while (messages.size() > MAX_MESSAGES) {
            messages.remove(0);
        }

        final TextView header = new TextView(fragment.getParentActivity());
        header.setText(LocaleController.getString(R.string.XtelGhostPreviewInfo));
        header.setTextSize(13);
        header.setGravity(Gravity.START);
        header.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(6), AndroidUtilities.dp(16), AndroidUtilities.dp(8));
        header.setTextColor(Theme.getColor(Theme.key_dialogTextGray2));

        final LinearLayout rows = new LinearLayout(fragment.getParentActivity());
        rows.setOrientation(LinearLayout.VERTICAL);

        if (messages.isEmpty()) {
            final TextView empty = new TextView(fragment.getParentActivity());
            empty.setText(LocaleController.getString(R.string.XtelGhostPreviewEmpty));
            empty.setTextSize(14);
            empty.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(12), AndroidUtilities.dp(16), AndroidUtilities.dp(12));
            empty.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            rows.addView(empty, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));
        } else {
            for (int a = 0; a < messages.size(); a++) {
                final MessageObject messageObject = messages.get(a);
                final CharSequence sender = senderOf(messageObject);
                CharSequence text = messageObject.messageText;
                if (text == null) {
                    text = messageObject.messageOwner.media != null
                            ? LocaleController.getString(R.string.XtelGhostPreviewMedia)
                            : "";
                }

                final SpannableStringBuilder line = new SpannableStringBuilder();
                line.append(sender).append(": ");
                final int start = line.length();
                line.append(text == null ? "" : text);
                try {
                    line.setSpan(new ForegroundColorSpan(Theme.getColor(Theme.key_dialogTextBlack)),
                            start, line.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
                } catch (Exception ignore) {
                }

                final TextView rowText = new TextView(fragment.getParentActivity());
                rowText.setText(line);
                rowText.setTextSize(14);
                rowText.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(5), AndroidUtilities.dp(16), AndroidUtilities.dp(5));
                rowText.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
                rows.addView(rowText, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));

                final TextView time = new TextView(fragment.getParentActivity());
                time.setText(LocaleController.formatDateChat(messageObject.messageOwner.date));
                time.setTextSize(12);
                time.setPadding(AndroidUtilities.dp(16), 0, AndroidUtilities.dp(16), AndroidUtilities.dp(7));
                time.setTextColor(Theme.getColor(Theme.key_dialogTextGray3));
                rows.addView(time, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));
            }
        }

        final ScrollView scrollView = new ScrollView(fragment.getParentActivity());
        scrollView.addView(rows, LayoutHelper.createScroll(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT, Gravity.TOP));
        scrollView.setPadding(0, 0, 0, AndroidUtilities.dp(4));

        final LinearLayout content = new LinearLayout(fragment.getParentActivity());
        content.setOrientation(LinearLayout.VERTICAL);
        content.addView(header, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));
        content.addView(scrollView, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));

        final AlertDialog.Builder builder = new AlertDialog.Builder(fragment.getParentActivity());
        builder.setTitle(dialogName());
        builder.setView(content);
        builder.setPositiveButton(LocaleController.getString(R.string.XtelGhostOpenChat), (dialog, which) -> openChat());
        builder.setNegativeButton(LocaleController.getString(R.string.Close), null);
        final AlertDialog alertDialog = builder.create();
        alertDialog.setCanceledOnTouchOutside(true);
        alertDialog.show();
    }

    private void openChat() {
        if (fragment.getParentActivity() == null) {
            return;
        }
        final android.os.Bundle args = new android.os.Bundle();
        args.putLong("dialog_id", dialogId);
        fragment.presentFragment(new ChatActivity(args));
    }
}
