package io.github.aburston.boardgameconcept;

import android.app.Activity;
import android.os.Bundle;
import android.widget.ScrollView;
import android.widget.TextView;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;

/** The licences of what is in the app, as the build wrote them down. */
public class NoticesActivity extends Activity {
    private static final String NOTICES = "THIRD_PARTY_NOTICES.txt";

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        TextView text = new TextView(this);
        text.setTextColor(getResources().getColor(R.color.paper, getTheme()));
        text.setTextSize(12);
        text.setTextIsSelectable(true);
        int margin = Math.round(16 * getResources().getDisplayMetrics().density);
        text.setPadding(margin, margin, margin, margin);
        try {
            text.setText(read());
        } catch (IOException error) {
            text.setText(error.toString());
        }
        ScrollView scroll = new ScrollView(this);
        scroll.setFitsSystemWindows(true);
        scroll.addView(text);
        setContentView(scroll);
    }

    private String read() throws IOException {
        try (InputStream in = getAssets().open(NOTICES)) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] some = new byte[8192];
            for (int read = in.read(some); read >= 0; read = in.read(some)) {
                out.write(some, 0, read);
            }
            return out.toString("UTF-8");
        }
    }
}
