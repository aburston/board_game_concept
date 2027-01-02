package io.github.aburston.boardgameconcept;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.res.AssetManager;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

/**
 * The game itself: a program of its own, run by the app.
 *
 * It is `bgc app`, of `blood/commands/app.blood`, which says how it is talked
 * to. It ends when the app does, because what it reads from is closed then.
 */
final class Game {
    /** What the page's files are kept under, in the app and on the phone. */
    private static final String PAGES = "pages";

    /** Named as a library because only a library is put where a program may
        be run from. */
    private static final String PROGRAM = "libbgc.so";

    private static Process running;
    private static BufferedReader says;

    private Game() { }

    /**
     * Where the game is, what proves us its player and what proves us this
     * app. Started if it is not running; asked again, it gives another token.
     */
    static synchronized String[] start(Context app) throws IOException {
        if (running == null || !running.isAlive()) {
            File files = app.getFilesDir();
            File pages = new File(app.getCodeCacheDir(), PAGES);
            unpack(app, pages);
            ProcessBuilder program = new ProcessBuilder(
                    new File(app.getApplicationInfo().nativeLibraryDir, PROGRAM)
                            .getPath(),
                    "app", "--base-path", files.getPath());
            program.environment().put("BOARD_GAME_PAGES", pages.getPath());
            program.environment().put("TMPDIR", app.getCacheDir().getPath());
            program.redirectErrorStream(true);
            running = program.start();
            says = new BufferedReader(new InputStreamReader(
                    running.getInputStream(), StandardCharsets.UTF_8));
        } else {
            OutputStream asked = running.getOutputStream();
            asked.write('\n');
            asked.flush();
        }
        // a line of three words, or of why not after a mark
        StringBuilder all = new StringBuilder();
        for (String line = says.readLine(); line != null; line = says.readLine()) {
            if (line.startsWith("http://")) {
                return line.split(" ");
            }
            if (line.startsWith("! ")) {
                throw new IOException(line.substring(2));
            }
            all.append(line).append('\n');
        }
        throw new IOException("the game ended: " + all.toString().trim());
    }

    /** Put the page's files where the game can read them, once for each build
        of the app. */
    private static void unpack(Context app, File pages) throws IOException {
        File whole = new File(pages, "of-" + built(app));
        if (whole.exists()) {
            return;
        }
        AssetManager assets = app.getAssets();
        if (pages.isDirectory()) {
            for (File old : pages.listFiles()) {
                old.delete();
            }
        } else if (!pages.mkdirs()) {
            throw new IOException("could not make " + pages);
        }
        byte[] some = new byte[65536];
        for (String name : assets.list(PAGES)) {
            try (InputStream in = assets.open(PAGES + "/" + name);
                 OutputStream out = new FileOutputStream(new File(pages, name))) {
                for (int read = in.read(some); read >= 0; read = in.read(some)) {
                    out.write(some, 0, read);
                }
            }
        }
        // last, so that what was cut short is done again
        if (!whole.createNewFile()) {
            throw new IOException("could not write " + whole);
        }
    }

    private static String built(Context app) {
        try {
            PackageInfo about = app.getPackageManager()
                    .getPackageInfo(app.getPackageName(), 0);
            return about.getLongVersionCode() + "-" + about.lastUpdateTime;
        } catch (PackageManager.NameNotFoundException nowhere) {
            throw new IllegalStateException(nowhere);
        }
    }
}
