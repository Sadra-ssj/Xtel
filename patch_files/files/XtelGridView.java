package org.telegram.ui;

import android.content.Context;
import android.text.TextUtils;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.GridLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.FileLog;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.R;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.NotificationCenter;
import org.telegram.messenger.UserObject;
import org.telegram.messenger.XtelChatFolders;
import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.ActionBar.ThemeBind;
import org.telegram.ui.Components.AvatarDrawable;
import org.telegram.ui.Components.BackupImageView;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;
import org.telegram.ui.Components.XtelPreviewGlyph;

/**
 * Xtel item 5: the second layout of a chat folder - a square-profile grid.
 *
 * <p>Telegram only knows the one-row chat list. This grid draws each chat as a square tile: the
 * profile picture fills a rounded square, the name sits under it in one line and the unread counter
 * is the same badge as the list, so nothing about the chat itself changes - only how it is laid out.</p>
 *
 * <p>It is a view of its own that is put over the folder's list and reads the rows the list already
 * holds (the folder's adapter), so the order, the filters, pinning and sorting stay in one place and
 * the two layouts can never disagree. The list is hidden while the grid is shown; pull-to-refresh and
 * the archive gesture stay on the list, so the folder menu is the way back to it.</p>
 */
public class XtelGridView extends FrameLayout implements NotificationCenter.NotificationCenterDelegate {

    /** the folder's rows, read from the list adapter of the same page */
    public interface Source {
        int xtelDialogRowCount();

        boolean xtelIsDialogRow(int row);

        TLRPC.Dialog xtelDialogAt(int row);

        void xtelOpenDialog(long dialogId);

        void xtelPreviewDialog(long dialogId, int maxMessages);
    }

    private final int currentAccount;
    private final Source source;
    private final RecyclerListView listView;
    private final GridAdapter adapter;
    private final GridLayoutManager gridLayoutManager;
    private final AvatarDrawable avatarDrawable = new AvatarDrawable();

    public XtelGridView(Context context, int currentAccount, Theme.ResourcesProvider resourcesProvider, Source source) {
        super(context);
        this.currentAccount = currentAccount;
        this.source = source;

        avatarDrawable.setRoundRadius(AndroidUtilities.dp(14));
        ThemeBind.backgroundColor(this, Theme.key_windowBackgroundWhite);

        adapter = new GridAdapter();
        listView = new RecyclerListView(context);
        gridLayoutManager = new GridLayoutManager(context, 4);
        listView.setLayoutManager(gridLayoutManager);
        listView.setAdapter(adapter);
        listView.setVerticalScrollBarEnabled(false);
        listView.setOverScrollMode(View.OVER_SCROLL_NEVER);
        listView.setClipToPadding(false);
        listView.setPadding(AndroidUtilities.dp(2), AndroidUtilities.dp(4), AndroidUtilities.dp(2), AndroidUtilities.dp(12));
        addView(listView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));

        refresh();
    }

    /** re-reads the folder's rows; cheap - the list already holds them in its own order */
    public void refresh() {
        adapter.refresh();
    }

    @Override
    protected void onMeasure(int widthMeasureSpec, int heightMeasureSpec) {
        final int availableWidth = Math.max(0, MeasureSpec.getSize(widthMeasureSpec) - getPaddingLeft() - getPaddingRight());
        final int preferred = XtelChatFolders.gridColumns(currentAccount);
        final int requested = preferred == 5 ? 5 : 4;
        // Never squeeze five columns into a narrow/landscape window. Use the actual measured parent
        // width, not displaySize, so split-screen, insets and tablets are handled correctly.
        final int columns = availableWidth >= AndroidUtilities.dp(requested * 64) ? requested : 4;
        if (gridLayoutManager.getSpanCount() != columns) {
            gridLayoutManager.setSpanCount(columns);
        }
        super.onMeasure(widthMeasureSpec, heightMeasureSpec);
    }

    @Override
    protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        NotificationCenter.getInstance(currentAccount).addObserver(this, NotificationCenter.dialogsNeedReload);
        refresh();
    }

    @Override
    protected void onDetachedFromWindow() {
        super.onDetachedFromWindow();
        NotificationCenter.getInstance(currentAccount).removeObserver(this, NotificationCenter.dialogsNeedReload);
    }

    @Override
    public void didReceivedNotification(int id, int account, Object... args) {
        if (id == NotificationCenter.dialogsNeedReload && account == currentAccount) {
            refresh();
        }
    }

    private class GridAdapter extends RecyclerView.Adapter<GridAdapter.Holder> {
        private final java.util.ArrayList<TLRPC.Dialog> dialogs = new java.util.ArrayList<>();

        void refresh() {
            dialogs.clear();
            final int rows;
            try {
                rows = source.xtelDialogRowCount();
            } catch (Exception e) {
                FileLog.e(e);
                notifyDataSetChanged();
                return;
            }
            for (int i = 0; i < rows; i++) {
                try {
                    if (!source.xtelIsDialogRow(i)) {
                        continue;
                    }
                    final TLRPC.Dialog dialog = source.xtelDialogAt(i);
                    if (dialog != null && dialog.id != 0) {
                        dialogs.add(dialog);
                    }
                } catch (Exception e) {
                    FileLog.e(e);
                }
            }
            notifyDataSetChanged();
        }

        @NonNull
        @Override
        public Holder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            final GridCell cell = new GridCell(parent.getContext());
            cell.setLayoutParams(new RecyclerView.LayoutParams(
                    RecyclerView.LayoutParams.MATCH_PARENT, RecyclerView.LayoutParams.WRAP_CONTENT));
            return new Holder(cell);
        }

        @Override
        public void onBindViewHolder(@NonNull Holder holder, int position) {
            holder.cell.bind(dialogs.get(position));
        }

        @Override
        public int getItemCount() {
            return dialogs.size();
        }

        class Holder extends RecyclerView.ViewHolder {
            final GridCell cell;

            Holder(GridCell cell) {
                super(cell);
                this.cell = cell;
            }
        }
    }

    private class GridCell extends FrameLayout {
        private final BackupImageView avatar;
        private final TextView name;
        private final TextView badge;
        private final ImageView previewButton;
        private long boundDialogId;
        private final AvatarDrawable drawable = new AvatarDrawable();

        GridCell(Context context) {
            super(context);
            setPadding(AndroidUtilities.dp(4), AndroidUtilities.dp(4), AndroidUtilities.dp(4), AndroidUtilities.dp(6));

            final FrameLayout holder = new FrameLayout(context);
            avatar = new BackupImageView(context);
            avatar.setRoundRadius(AndroidUtilities.dp(14));
            holder.addView(avatar, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));

            badge = new TextView(context);
            badge.setGravity(Gravity.CENTER);
            badge.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
            badge.setTypeface(AndroidUtilities.bold());
            badge.setTextColor(Theme.getColor(Theme.key_chats_unreadCounterText));
            badge.setPadding(AndroidUtilities.dp(4), 0, AndroidUtilities.dp(4), 0);
            badge.setVisibility(View.GONE);
            holder.addView(badge, LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, AndroidUtilities.dp(19),
                    Gravity.TOP | Gravity.END, 0, AndroidUtilities.dp(2), AndroidUtilities.dp(2), 0));
            previewButton = new ImageView(context);
            previewButton.setImageDrawable(new XtelPreviewGlyph());
            previewButton.setScaleType(ImageView.ScaleType.CENTER);
            previewButton.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_actionBarDefaultSelector), 2));
            previewButton.setContentDescription(LocaleController.getString(R.string.XtelPreviewMessages));
            previewButton.setOnClickListener(v -> {
                if (boundDialogId != 0) {
                    source.xtelPreviewDialog(boundDialogId, 20);
                }
            });
            holder.addView(previewButton, LayoutHelper.createFrame(AndroidUtilities.dp(48), AndroidUtilities.dp(48),
                    Gravity.BOTTOM | Gravity.END));
            addView(holder, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));

            name = new TextView(context);
            name.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
            name.setSingleLine(true);
            name.setEllipsize(TextUtils.TruncateAt.END);
            name.setGravity(Gravity.CENTER_HORIZONTAL);
            ThemeBind.textColor(name, Theme.key_chats_name);
            addView(name, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, AndroidUtilities.dp(18),
                    Gravity.CENTER_HORIZONTAL, 0, 4, 0, 0));
        }

        @Override
        protected void onMeasure(int widthMeasureSpec, int heightMeasureSpec) {
            final int width = MeasureSpec.getSize(widthMeasureSpec);
            final int avatarSize = Math.max(AndroidUtilities.dp(20),
                    width - getPaddingLeft() - getPaddingRight());
            final View holder = getChildAt(0);
            if (holder != null && holder.getLayoutParams() != null) {
                holder.getLayoutParams().height = avatarSize;
            }
            final int height = avatarSize + AndroidUtilities.dp(4) + AndroidUtilities.dp(18) + getPaddingBottom();
            super.onMeasure(MeasureSpec.makeMeasureSpec(width, MeasureSpec.EXACTLY),
                    MeasureSpec.makeMeasureSpec(height, MeasureSpec.EXACTLY));
        }

        void bind(TLRPC.Dialog dialog) {
            boundDialogId = dialog.id;
            final MessagesController messagesController = MessagesController.getInstance(currentAccount);
            CharSequence title = "";
            if (dialog.id > 0) {
                TLRPC.User user = messagesController.getUser(dialog.id);
                if (user != null) {
                    avatar.setForUserOrChat(user, drawable);
                    title = UserObject.getUserName(user);
                }
            } else {
                TLRPC.Chat chat = messagesController.getChat(-dialog.id);
                if (chat != null) {
                    avatar.setForUserOrChat(chat, drawable);
                    title = chat.title == null ? "" : chat.title;
                }
            }
            name.setText(title);

            final int count = Math.max(0, dialog.unread_count) + (dialog.unread_mark ? 1 : 0);
            if (count > 0) {
                badge.setText(count > 99 ? "99+" : String.valueOf(count));
                final boolean muted = messagesController.isDialogMuted(dialog.id, 0);
                badge.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(10),
                        Theme.getColor(muted ? Theme.key_chats_unreadCounterMuted : Theme.key_chats_unreadCounter)));
                badge.setVisibility(View.VISIBLE);
            } else {
                badge.setVisibility(View.GONE);
            }

            setContentDescription(title + (count > 0 ? ", " + count : "")
                    + (dialog.pinned ? ", pinned" : ""));

            setOnClickListener(v -> {
                try {
                    source.xtelOpenDialog(dialog.id);
                } catch (Exception e) {
                    FileLog.e(e);
                }
            });
        }
    }
}
