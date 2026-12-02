package org.telegram.ui;

import android.content.Context;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import org.telegram.messenger.LocaleController;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.NotificationCenter;
import org.telegram.messenger.R;
import org.telegram.messenger.XtelChatFolders;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.Cells.HeaderCell;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Cells.TextInfoPrivacyCell;
import org.telegram.ui.Cells.TextSettingsCell;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;
import org.telegram.ui.Components.XtelFullWidth;

/**
 * Central registry for Xtel-only settings. Per-folder overrides remain in each folder's menu;
 * this screen controls the defaults and global application-wide options.
 */
public class XtelSettingsActivity extends BaseFragment {
    private static final int TYPE_HEADER = 0;
    private static final int TYPE_CHECK = 1;
    private static final int TYPE_VALUE = 2;
    private static final int TYPE_INFO = 3;

    private static final int ROW_APPEARANCE_HEADER = 0;
    private static final int ROW_APP_ICON = 1;
    private static final int ROW_APP_ICON_INFO = 2;
    private static final int ROW_CHATS_HEADER = 3;
    private static final int ROW_ICON_TABS = 4;
    private static final int ROW_ICON_TABS_INFO = 5;
    private static final int ROW_DEFAULT_LAYOUT = 6;
    private static final int ROW_DEFAULT_LAYOUT_INFO = 7;
    private static final int ROW_DEFAULT_SORT = 8;
    private static final int ROW_DEFAULT_SORT_INFO = 9;
    private static final int ROW_PRIVACY_HEADER = 10;
    private static final int ROW_GHOST_MODE = 11;
    private static final int ROW_GHOST_MODE_INFO = 12;
    private static final int ROW_MESSAGES_HEADER = 13;
    private static final int ROW_FULL_WIDTH = 14;
    private static final int ROW_FULL_WIDTH_INFO = 15;
    private static final int ROW_COUNT = 16;

    private static final LauncherIconController.LauncherIcon[] XTELL_ICONS = {
            LauncherIconController.LauncherIcon.DEFAULT,
            LauncherIconController.LauncherIcon.GOLD,
            LauncherIconController.LauncherIcon.BRONZE,
            LauncherIconController.LauncherIcon.PURPLE
    };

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
        if (position == ROW_APP_ICON) {
            showIconThemeDialog();
        } else if (position == ROW_ICON_TABS) {
            XtelChatFolders.setIconTabs(currentAccount, !XtelChatFolders.iconTabs(currentAccount));
            adapter.notifyItemChanged(ROW_ICON_TABS);
            notifyDialogsChanged();
        } else if (position == ROW_DEFAULT_LAYOUT) {
            showDefaultLayoutDialog();
        } else if (position == ROW_DEFAULT_SORT) {
            showDefaultSortDialog();
        } else if (position == ROW_GHOST_MODE) {
            XtelChatFolders.setGhostMode(currentAccount, !XtelChatFolders.ghostMode(currentAccount));
            adapter.notifyItemChanged(ROW_GHOST_MODE);
        } else if (position == ROW_FULL_WIDTH) {
            XtelFullWidth.setEnabled(!XtelFullWidth.isEnabled());
            adapter.notifyItemChanged(ROW_FULL_WIDTH);
        }
    }

    private void notifyDialogsChanged() {
        MessagesController.getInstance(currentAccount).sortDialogs(null);
        NotificationCenter.getInstance(currentAccount)
                .postNotificationName(NotificationCenter.dialogsNeedReload, true);
    }

    private void showIconThemeDialog() {
        if (getParentActivity() == null) {
            return;
        }
        CharSequence[] labels = new CharSequence[XTELL_ICONS.length];
        for (int i = 0; i < XTELL_ICONS.length; i++) {
            labels[i] = LocaleController.getString(XTELL_ICONS[i].title);
        }
        AlertDialog.Builder builder = new AlertDialog.Builder(getParentActivity());
        builder.setTitle(LocaleController.getString(R.string.XtelAppIconTheme));
        builder.setItems(labels, (dialog, which) -> {
            if (which >= 0 && which < XTELL_ICONS.length) {
                LauncherIconController.setIcon(XTELL_ICONS[which]);
                adapter.notifyItemChanged(ROW_APP_ICON);
            }
        });
        builder.setNegativeButton(LocaleController.getString(R.string.Cancel), null);
        builder.show();
    }

    private void showDefaultLayoutDialog() {
        if (getParentActivity() == null) {
            return;
        }
        CharSequence[] labels = {
                LocaleController.getString(R.string.XtelLayoutList),
                LocaleController.getString(R.string.XtelLayoutGrid)
        };
        AlertDialog.Builder builder = new AlertDialog.Builder(getParentActivity());
        builder.setTitle(LocaleController.getString(R.string.XtelDefaultFolderLayout));
        builder.setItems(labels, (dialog, which) -> {
            XtelChatFolders.setDefaultLayoutMode(
                    currentAccount,
                    which == 1 ? XtelChatFolders.LAYOUT_GRID : XtelChatFolders.LAYOUT_LIST
            );
            adapter.notifyItemChanged(ROW_DEFAULT_LAYOUT);
            notifyDialogsChanged();
        });
        builder.setNegativeButton(LocaleController.getString(R.string.Cancel), null);
        builder.show();
    }

    private void showDefaultSortDialog() {
        if (getParentActivity() == null) {
            return;
        }
        CharSequence[] labels = {
                LocaleController.getString(R.string.XtelDefaultSortMoreAndLastSeen),
                LocaleController.getString(R.string.XtelDefaultSortNewest)
        };
        AlertDialog.Builder builder = new AlertDialog.Builder(getParentActivity());
        builder.setTitle(LocaleController.getString(R.string.XtelDefaultFolderSort));
        builder.setItems(labels, (dialog, which) -> {
            XtelChatFolders.setDefaultSortMode(
                    currentAccount,
                    which == 1 ? XtelChatFolders.SORT_NEWEST : XtelChatFolders.SORT_MORE_AND_LAST_SEEN
            );
            adapter.notifyItemChanged(ROW_DEFAULT_SORT);
            notifyDialogsChanged();
        });
        builder.setNegativeButton(LocaleController.getString(R.string.Cancel), null);
        builder.show();
    }

    private String currentIconTitle() {
        for (LauncherIconController.LauncherIcon icon : XTELL_ICONS) {
            if (LauncherIconController.isEnabled(icon)) {
                return LocaleController.getString(icon.title);
            }
        }
        if (LauncherIconController.isEnabled(LauncherIconController.LauncherIcon.AQUA)) {
            return LocaleController.getString(R.string.AppIconAqua);
        }
        return LocaleController.getString(R.string.AppIconDefault);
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
            int type = holder.getItemViewType();
            return type == TYPE_CHECK || type == TYPE_VALUE;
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
            int type = holder.getItemViewType();
            if (type == TYPE_HEADER) {
                String title;
                if (position == ROW_APPEARANCE_HEADER) {
                    title = LocaleController.getString(R.string.XtelAppearanceSection);
                } else if (position == ROW_CHATS_HEADER) {
                    title = LocaleController.getString(R.string.XtelChatsSection);
                } else if (position == ROW_PRIVACY_HEADER) {
                    title = LocaleController.getString(R.string.XtelPrivacySection);
                } else {
                    title = LocaleController.getString(R.string.XtelMessagesSection);
                }
                ((HeaderCell) holder.itemView).setText(title);
            } else if (type == TYPE_CHECK) {
                TextCheckCell cell = (TextCheckCell) holder.itemView;
                if (position == ROW_ICON_TABS) {
                    cell.setTextAndCheck(
                            LocaleController.getString(R.string.XtelIconTabs),
                            XtelChatFolders.iconTabs(currentAccount),
                            true
                    );
                } else if (position == ROW_GHOST_MODE) {
                    cell.setTextAndCheck(
                            LocaleController.getString(R.string.XtelGhostMode),
                            XtelChatFolders.ghostMode(currentAccount),
                            true
                    );
                } else {
                    cell.setTextAndCheck(
                            LocaleController.getString(R.string.XtelFullWidthMessages),
                            XtelFullWidth.isEnabled(),
                            false
                    );
                }
            } else if (type == TYPE_VALUE) {
                TextSettingsCell cell = (TextSettingsCell) holder.itemView;
                if (position == ROW_APP_ICON) {
                    cell.setTextAndValue(
                            LocaleController.getString(R.string.XtelAppIconTheme),
                            currentIconTitle(),
                            true
                    );
                } else if (position == ROW_DEFAULT_LAYOUT) {
                    cell.setTextAndValue(
                            LocaleController.getString(R.string.XtelDefaultFolderLayout),
                            LocaleController.getString(XtelChatFolders.defaultLayoutMode(currentAccount) == XtelChatFolders.LAYOUT_GRID
                                    ? R.string.XtelLayoutGrid : R.string.XtelLayoutList),
                            true
                    );
                } else {
                    cell.setTextAndValue(
                            LocaleController.getString(R.string.XtelDefaultFolderSort),
                            LocaleController.getString(XtelChatFolders.defaultSortMode(currentAccount) == XtelChatFolders.SORT_NEWEST
                                    ? R.string.XtelSortNewest : R.string.XtelSortMoreAndLastSeen),
                            false
                    );
                }
            } else {
                String info;
                if (position == ROW_APP_ICON_INFO) {
                    info = LocaleController.getString(R.string.XtelAppIconThemeInfo);
                } else if (position == ROW_ICON_TABS_INFO) {
                    info = LocaleController.getString(R.string.XtelIconTabsInfo);
                } else if (position == ROW_DEFAULT_LAYOUT_INFO) {
                    info = LocaleController.getString(R.string.XtelDefaultFolderLayoutInfo);
                } else if (position == ROW_DEFAULT_SORT_INFO) {
                    info = LocaleController.getString(R.string.XtelDefaultFolderSortInfo);
                } else if (position == ROW_GHOST_MODE_INFO) {
                    info = LocaleController.getString(R.string.XtelGhostModeInfo);
                } else {
                    info = LocaleController.getString(R.string.XtelFullWidthMessagesInfo);
                }
                ((TextInfoPrivacyCell) holder.itemView).setText(info);
            }
        }

        @Override
        public int getItemViewType(int position) {
            if (position == ROW_APPEARANCE_HEADER || position == ROW_CHATS_HEADER
                    || position == ROW_PRIVACY_HEADER || position == ROW_MESSAGES_HEADER) {
                return TYPE_HEADER;
            }
            if (position == ROW_ICON_TABS || position == ROW_GHOST_MODE || position == ROW_FULL_WIDTH) {
                return TYPE_CHECK;
            }
            if (position == ROW_APP_ICON || position == ROW_DEFAULT_LAYOUT || position == ROW_DEFAULT_SORT) {
                return TYPE_VALUE;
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
