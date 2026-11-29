package org.telegram.ui.Components;

import org.telegram.messenger.ChatObject;
import org.telegram.messenger.DialogObject;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.R;
import org.telegram.tgnet.TLRPC;

/**
 * Xtel: picks one of our own minimal folder glyphs for a chat folder tab. The choice is based on
 * the type of chats the folder is built from, so the strip stays readable without any extra
 * labels and never looks like another client's icon set.
 */
public class XtelFolderIcons {

    public static int iconFor(int account, MessagesController.DialogFilter filter) {
        if (filter == null || filter.isDefault()) {
            return R.drawable.xtel_folder_all;
        }

        final String title = filter.name == null ? "" : filter.name.toLowerCase();
        if (title.contains("owner") || title.contains("مالک") || title.contains("ادمین")) {
            return R.drawable.xtel_folder_owner;
        }
        if (title.contains("fav") || title.contains("star") || title.contains("saved")
                || title.contains("علاقه") || title.contains("ذخیره") || title.contains("ستاره")) {
            return R.drawable.xtel_folder_star;
        }

        // A folder that pins one single chat is best described by that chat's own type.
        if (filter.alwaysShow.size() == 1 && filter.neverShow.isEmpty()) {
            final long dialogId = filter.alwaysShow.get(0);
            if (DialogObject.isUserDialog(dialogId)) {
                final TLRPC.User user = MessagesController.getInstance(account).getUser(dialogId);
                if (user != null && user.bot) {
                    return R.drawable.xtel_folder_bot;
                }
                return R.drawable.xtel_folder_user;
            }
            final TLRPC.Chat chat = MessagesController.getInstance(account).getChat(-dialogId);
            if (chat != null) {
                if (chat.megagroup) {
                    return R.drawable.xtel_folder_supergroup;
                }
                if (ChatObject.isChannel(chat)) {
                    return R.drawable.xtel_folder_channel;
                }
                return R.drawable.xtel_folder_group;
            }
        }

        final int kinds = filter.flags & (MessagesController.DIALOG_FILTER_FLAG_CONTACTS
                | MessagesController.DIALOG_FILTER_FLAG_NON_CONTACTS
                | MessagesController.DIALOG_FILTER_FLAG_GROUPS
                | MessagesController.DIALOG_FILTER_FLAG_CHANNELS
                | MessagesController.DIALOG_FILTER_FLAG_BOTS);
        if (kinds == MessagesController.DIALOG_FILTER_FLAG_CHANNELS) {
            return R.drawable.xtel_folder_channel;
        }
        if (kinds == MessagesController.DIALOG_FILTER_FLAG_GROUPS) {
            return R.drawable.xtel_folder_group;
        }
        if (kinds == MessagesController.DIALOG_FILTER_FLAG_BOTS) {
            return R.drawable.xtel_folder_bot;
        }
        if (kinds == MessagesController.DIALOG_FILTER_FLAG_CONTACTS
                || kinds == MessagesController.DIALOG_FILTER_FLAG_NON_CONTACTS) {
            return R.drawable.xtel_folder_user;
        }
        if (kinds == (MessagesController.DIALOG_FILTER_FLAG_GROUPS | MessagesController.DIALOG_FILTER_FLAG_CHANNELS)) {
            return R.drawable.xtel_folder_supergroup;
        }
        return R.drawable.xtel_folder_plain;
    }
}
