package io.github.aburston.boardgameconcept;

import android.app.Activity;
import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.os.Bundle;
import android.util.Log;
import android.view.Gravity;
import android.view.ViewGroup;
import android.webkit.CookieManager;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.TextView;

import java.io.IOException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * The whole app: a browser on the game's own page, served from inside it.
 *
 * {@link Game} starts the server, and says its address and what proves us to
 * it. This shows it.
 */
public class MainActivity extends Activity {
    private static final String TAG = "BloodBoardGame";

    /** Which the page's requests are proved by. */
    private static final String COOKIE = "bgc_session";

    /** Without this the server answers nothing, so that
        the phone's other apps, which can reach it, get nothing from it. */
    private static final String APP_COOKIE = "bgc_app";

    /** Kept from the page's scripts, and sent with all it asks for. */
    private static final String KEPT = "; Path=/; HttpOnly; SameSite=Lax";

    /** One thread for the process: the game is started once, whatever becomes
        of the screen that asked. */
    private static final ExecutorService STARTER =
            Executors.newSingleThreadExecutor();

    private FrameLayout frame;
    private WebView page;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        frame = new FrameLayout(this);
        frame.setBackgroundColor(getColorCompat(R.color.night));
        // keeps the page out from under the system's bars and the keyboard
        frame.setFitsSystemWindows(true);
        setContentView(frame);
        say(getString(R.string.starting));

        final Context app = getApplicationContext();
        STARTER.execute(() -> {
            try {
                String[] started = Game.start(app);
                runOnUiThread(() -> show(started[0], started[1], started[2]));
            } catch (IOException | RuntimeException error) {
                Log.e(TAG, "the game could not be started", error);
                String why = error.getMessage();
                runOnUiThread(() -> say(getString(
                        R.string.not_started,
                        why == null ? error.toString() : why)));
            }
        });
    }

    private void show(String url, String token, String key) {
        if (isDestroyed()) {
            return;
        }
        // so that android/drive.cjs can see the page of a debug build
        WebView.setWebContentsDebuggingEnabled((getApplicationInfo().flags
                & ApplicationInfo.FLAG_DEBUGGABLE) != 0);
        page = new WebView(this);
        page.setBackgroundColor(getColorCompat(R.color.night));
        WebSettings settings = page.getSettings();
        settings.setJavaScriptEnabled(true);
        // the page keeps the volume, and what has been seen, in localStorage
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        page.setWebChromeClient(new WebChromeClient());
        page.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(
                    WebView view, WebResourceRequest request) {
                // the game and nowhere else
                return !request.getUrl().toString().startsWith(url);
            }
        });
        frame.removeAllViews();
        frame.addView(page, filling());

        CookieManager cookies = CookieManager.getInstance();
        cookies.setCookie(url, APP_COOKIE + "=" + key + KEPT);
        cookies.setCookie(
                url, COOKIE + "=" + token + KEPT,
                set -> {
                    if (page != null) {
                        page.loadUrl(url);
                    }
                });
    }

    /** Words in the middle of the screen, where the page is not there. */
    private void say(String words) {
        TextView text = new TextView(this);
        text.setText(words);
        text.setTextColor(getColorCompat(R.color.paper));
        text.setTextSize(16);
        text.setGravity(Gravity.CENTER);
        text.setTextIsSelectable(true);
        int margin = Math.round(24 * getResources().getDisplayMetrics().density);
        text.setPadding(margin, margin, margin, margin);
        frame.removeAllViews();
        frame.addView(text, filling());
    }

    private static FrameLayout.LayoutParams filling() {
        return new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT);
    }

    private int getColorCompat(int colour) {
        return getResources().getColor(colour, getTheme());
    }

    /** Back is the page's back, until there is nowhere to go back to. */
    @Override
    public void onBackPressed() {
        if (page != null && page.canGoBack()) {
            page.goBack();
        } else {
            super.onBackPressed();
        }
    }

    // a page nobody is looking at does not go on playing its music

    @Override
    protected void onPause() {
        if (page != null) {
            page.onPause();
            page.pauseTimers();
        }
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (page != null) {
            page.resumeTimers();
            page.onResume();
        }
    }

    @Override
    protected void onDestroy() {
        if (page != null) {
            frame.removeAllViews();
            // the timers are the process's, not the page's
            page.resumeTimers();
            page.destroy();
            page = null;
        }
        super.onDestroy();
    }
}
