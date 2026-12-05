package org.telegram.ui;

import android.content.Context;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import org.telegram.messenger.LocaleController;
import org.telegram.messenger.R;
import com.xtel.core.XtelSettings;
import org.telegram.messenger.XtelChatFolders;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.HeaderCell;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Cells.TextInfoPrivacyCell;
import org.telegram.ui.Cells.TextSettingsCell;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;
import org.telegram.ui.Components.XtelFullWidth;

/** Xtel-specific settings page. Keeps the stock Telegram settings untouched. */
public class XtelSettingsActivity extends BaseFragment {
    private static final int TYPE_HEADER = 0;
    private static final int TYPE_CHECK = 1;
    private static final int TYPE_VALUE = 2;
    private static final int TYPE_INFO = 3;

    private static final int ROW_GENERAL_HEADER = 0;
    private static final int ROW_FULL_WIDTH = 1;
    private static final int ROW_FULL_WIDTH_INFO = 2;
    private static final int ROW_CHATS_HEADER = 3;
    private static final int ROW_GHOST_MODE = 4;
    private static final int ROW_GHOST_MODE_INFO = 5;
    private static final int ROW_GHOST_ICON = 6;
    private static final int ROW_GHOST_ICON_INFO = 7;
    private static final int ROW_COUNT = 8;

    private RecyclerListView listView;
    private ListAdapter adapter;

    @Override
    protected boolean useSimpleActionBar() {
        return true;
    }

    @Override
    public View createView(Context context) {
        setHasOwnBackground(true);
        simpleActionBar.setBackButtonImage(R.drawable.ic_ab_back);
        simpleActionBar.setTitle(LocaleController.getString(R.string.XtelSettings));
        simpleActionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
            @Override
            public void onItemClick(int id) {
                if (id == -1) {
                    finishFragment();
                }
            }
        });

        FrameLayout frameLayout = new FrameLayout(context);
        fragmentView = frameLayout;

        listView = new RecyclerListView(context);
        listView.setSectionsDrawBackground(true);
        listView.setSections();
        listView.setLayoutManager(new LinearLayoutManager(context));
        listView.setVerticalScrollBarEnabled(false);
        listView.setAdapter(adapter = new ListAdapter(context));
        listView.setOnItemClickListener((view, position) -> onRowClicked(position));
        frameLayout.addView(listView, LayoutHelper.createFrame(
                LayoutHelper.MATCH_PARENT,
                LayoutHelper.MATCH_PARENT
        ));
        return fragmentView;
    }

    private void onRowClicked(int position) {
        if (position == ROW_FULL_WIDTH) {
            XtelFullWidth.setEnabled(!XtelFullWidth.isEnabled());
            adapter.notifyDataSetChanged();
        } else if (position == ROW_GHOST_MODE) {
            XtelSettings.setGhost(currentAccount, !XtelSettings.isGhost(currentAccount));
            adapter.notifyDataSetChanged();
        } else if (position == ROW_GHOST_ICON) {
            XtelSettings.setShowGhostIcon(!XtelSettings.showGhostIcon());
            adapter.notifyDataSetChanged();
        }
    }

    private class ListAdapter extends RecyclerListView.SelectionAdapter {
        private final Context context;

        private ListAdapter(Context context) {
            this.context = context;
        }

        @Override
        public int getItemCount() {
            return ROW_COUNT;
        }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) {
            return holder.getItemViewType() == TYPE_CHECK;
        }

        @NonNull
        @Override
        public RecyclerView.ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            View view;
            if (viewType == TYPE_HEADER) {
                view = new HeaderCell(context);
            } else if (viewType == TYPE_CHECK) {
                view = new TextCheckCell(context);
            } else if (viewType == TYPE_VALUE) {
                TextSettingsCell cell = new TextSettingsCell(context);
                cell.setCanDisable(true);
                view = cell;
            } else {
                view = new TextInfoPrivacyCell(context);
            }
            view.setLayoutParams(new RecyclerView.LayoutParams(
                    RecyclerView.LayoutParams.MATCH_PARENT,
                    RecyclerView.LayoutParams.WRAP_CONTENT
            ));
            return new RecyclerListView.Holder(view);
        }

        @Override
        public void onBindViewHolder(@NonNull RecyclerView.ViewHolder holder, int position) {
            if (holder.getItemViewType() == TYPE_HEADER) {
                ((HeaderCell) holder.itemView).setText(
                        position == ROW_CHATS_HEADER
                                ? LocaleController.getString(R.string.XtelChatsSection)
                                : LocaleController.getString(R.string.XtelSettings)
                );
            } else if (holder.getItemViewType() == TYPE_CHECK) {
                if (position == ROW_FULL_WIDTH) {
                    ((TextCheckCell) holder.itemView).setTextAndCheck(
                            LocaleController.getString(R.string.XtelFullWidthMessages),
                            XtelFullWidth.isEnabled(),
                            false
                    );
                } else if (position == ROW_GHOST_MODE) {
                    ((TextCheckCell) holder.itemView).setTextAndCheck(
                            LocaleController.getString(R.string.XtelGhostMode),
                            XtelSettings.isGhost(currentAccount),
                            false
                    );
                } else {
                    ((TextCheckCell) holder.itemView).setTextAndCheck(
                            "Ghost icon",
                            XtelSettings.showGhostIcon(),
                            false
                    );
                }
            } else {
                ((TextInfoPrivacyCell) holder.itemView).setText(
                        position == ROW_FULL_WIDTH_INFO
                                ? LocaleController.getString(R.string.XtelFullWidthMessagesInfo)
                                : position == ROW_GHOST_MODE_INFO
                                ? LocaleController.getString(R.string.XtelGhostModeInfo)
                                : position == ROW_GHOST_ICON_INFO
                                ? "Show the Ghost Mode icon in the top bar."
                                : LocaleController.getString(R.string.XtelSettingsInfo)
                );
            }
        }

        @Override
        public int getItemViewType(int position) {
            if (position == ROW_GENERAL_HEADER || position == ROW_CHATS_HEADER) {
                return TYPE_HEADER;
            }
            if (position == ROW_FULL_WIDTH || position == ROW_GHOST_MODE || position == ROW_GHOST_ICON) {
                return TYPE_CHECK;
            }
            return TYPE_INFO;
        }
    }

    @Override
    protected RecyclerListView getListViewForSimpleGlass() {
        return listView;
    }

    @Override
    public boolean isSupportEdgeToEdge() {
        return true;
    }
}
