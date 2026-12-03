package org.telegram.ui;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.PorterDuff;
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
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.R;
import org.telegram.messenger.NotificationCenter;
import org.telegram.messenger.UserObject;
import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.ActionBar.ThemeBind;
import org.telegram.ui.Components.AvatarDrawable;
import org.telegram.ui.Components.BackupImageView;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;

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

        /** Top padding reserved by the Telegram list for action bar, stories and folder tabs. */
        int xtelTopInset();

        boolean xtelIsDialogRow(int row);

        TLRPC.Dialog xtelDialogAt(int row);

        void xtelOpenDialog(long dialogId);

        void xtelPreviewDialog(long dialogId);
    }

    private final int currentAccount;
    private final Source source;
    private final RecyclerListView listView;
    private final GridAdapter adapter;
    private final AvatarDrawable avatarDrawable = new AvatarDrawable();

    public XtelGridView(Context context, int currentAccount, Theme.ResourcesProvider resourcesProvider, Source source) {
        super(context);
        this.currentAccount = currentAccount;
        this.source = source;

        avatarDrawable.setRoundRadius(AndroidUtilities.dp(14));
        ThemeBind.backgroundColor(this, Theme.key_windowBackgroundWhite);

        // Four columns on phones, five on wider screens; the 80dp target keeps names readable.
        final int columns = columnsForWidth(AndroidUtilities.displaySize.x);

        adapter = new GridAdapter();
        listView = new RecyclerListView(context);
        listView.setLayoutManager(new GridLayoutManager(context, columns));
        listView.setAdapter(adapter);
        listView.setVerticalScrollBarEnabled(false);
        listView.setOverScrollMode(View.OVER_SCROLL_NEVER);
        listView.setClipToPadding(false);
        listView.setPadding(AndroidUtilities.dp(2), AndroidUtilities.dp(4), AndroidUtilities.dp(2), AndroidUtilities.dp(12));
        addView(listView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));

        refresh();
    }

    private int columnsForWidth(int widthPx) {
        return Math.max(4, Math.min(5, widthPx / Math.max(1, AndroidUtilities.dp(80))));
    }

    private void refreshTopInset() {
        if (listView == null || source == null) {
            return;
        }
        int top = Math.max(0, source.xtelTopInset()) + AndroidUtilities.dp(4);
        if (listView.getPaddingTop() != top) {
            listView.setPadding(AndroidUtilities.dp(2), top, AndroidUtilities.dp(2), AndroidUtilities.dp(12));
        }
    }

    @Override
    protected void dispatchDraw(Canvas canvas) {
        refreshTopInset();
        super.dispatchDraw(canvas);
    }

    @Override
    protected void onMeasure(int widthMeasureSpec, int heightMeasureSpec) {
        refreshTopInset();
        super.onMeasure(widthMeasureSpec, heightMeasureSpec);
    }

    @Override
    protected void onSizeChanged(int width, int height, int oldWidth, int oldHeight) {
        super.onSizeChanged(width, height, oldWidth, oldHeight);
        refreshTopInset();
        if (width > 0 && listView != null && listView.getLayoutManager() instanceof GridLayoutManager) {
            GridLayoutManager manager = (GridLayoutManager) listView.getLayoutManager();
            int columns = columnsForWidth(width);
            if (manager.getSpanCount() != columns) {
                manager.setSpanCount(columns);
            }
        }
    }

    /** re-reads the folder's rows; cheap - the list already holds them in its own order */
    public void refresh() {
        adapter.refresh();
    }

    @Override
    protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        NotificationCenter.getInstance(currentAccount).addObserver(this, NotificationCenter.dialogsNeedReload);
        NotificationCenter.getInstance(currentAccount).addObserver(this, NotificationCenter.didSetNewTheme);
        refresh();
    }

    @Override
    protected void onDetachedFromWindow() {
        super.onDetachedFromWindow();
        NotificationCenter.getInstance(currentAccount).removeObserver(this, NotificationCenter.dialogsNeedReload);
        NotificationCenter.getInstance(currentAccount).removeObserver(this, NotificationCenter.didSetNewTheme);
    }

    @Override
    public void didReceivedNotification(int id, int account, Object... args) {
        if (account != currentAccount) {
            return;
        }
        if (id == NotificationCenter.dialogsNeedReload || id == NotificationCenter.didSetNewTheme) {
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
        private final ImageView previewIcon;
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

            previewIcon = new ImageView(context);
            previewIcon.setImageResource(R.drawable.xtel_preview);
            previewIcon.setScaleType(ImageView.ScaleType.CENTER_INSIDE);
            previewIcon.setPadding(AndroidUtilities.dp(5), AndroidUtilities.dp(5), AndroidUtilities.dp(5), AndroidUtilities.dp(5));
            previewIcon.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(14), Theme.getColor(Theme.key_dialogBackground)));
            previewIcon.setContentDescription(LocaleController.getString(R.string.XtelPreviewMessages));
            previewIcon.setFocusable(true);
            ThemeBind.colorFilter(previewIcon, Theme.key_chats_actionIcon, PorterDuff.Mode.SRC_IN);
            holder.addView(previewIcon, LayoutHelper.createFrame(AndroidUtilities.dp(28), AndroidUtilities.dp(28),
                    Gravity.BOTTOM | Gravity.END, 0, 0, AndroidUtilities.dp(2), AndroidUtilities.dp(2)));

            addView(holder, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));

            name = new TextView(context);
            name.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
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

            previewIcon.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(14), Theme.getColor(Theme.key_dialogBackground)));
            previewIcon.setOnClickListener(v -> {
                try {
                    source.xtelPreviewDialog(dialog.id);
                } catch (Exception e) {
                    FileLog.e(e);
                }
            });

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
