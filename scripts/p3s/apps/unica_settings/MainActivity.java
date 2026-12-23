package com.un1ca.settings;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ContentResolver;
import android.os.Bundle;
import android.os.PowerManager;
import android.os.SystemProperties;
import android.preference.Preference;
import android.preference.PreferenceCategory;
import android.preference.PreferenceFragment;
import android.preference.PreferenceScreen;
import android.preference.SwitchPreference;
import android.provider.Settings;
import android.view.MenuItem;

/** UN1CA Settings. The setting names are the ones UN1CA uses. */
public class MainActivity extends Activity {
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (getActionBar() != null) getActionBar().setDisplayHomeAsUpEnabled(true);
        if (b == null) getFragmentManager().beginTransaction().replace(android.R.id.content, new Page()).commit();
    }

    @Override public boolean onOptionsItemSelected(MenuItem i) {
        if (i.getItemId() == android.R.id.home) { finish(); return true; }
        return super.onOptionsItemSelected(i);
    }

    public static class Page extends PreferenceFragment implements Preference.OnPreferenceChangeListener {
        private static final String MIN_RATE = "min_refresh_rate";

        private ContentResolver cr() { return getActivity().getContentResolver(); }

        @Override public void onCreate(Bundle b) {
            super.onCreate(b);
            PreferenceScreen s = getPreferenceManager().createPreferenceScreen(getActivity());
            setPreferenceScreen(s);
            Preference v = new Preference(getActivity());
            v.setTitle(R.string.unica_rom_version_title);
            v.setSummary(SystemProperties.get("ro.unica.version", "-"));
            v.setSelectable(false);
            s.addPreference(v);
            PreferenceCategory ui = group(s, R.string.unica_ui_settings_title), extra = group(s, R.string.unica_extra_settings_title);
            add(ui, "unica_max_refresh_rate", R.string.unica_max_refresh_rate_title, R.string.max_rate_summary);
            add(ui, "persist.sys.unica.vulkan", R.string.unica_vulkan_title, R.string.unica_vulkan_summary);
            add(ui, "persist.sys.unica.bootsound", R.string.unica_boot_sound_title, 0);
            add(extra, "unica_allow_downgrade", R.string.unica_allow_downgrade_title, 0);
            add(extra, "unica_allow_sdkbypass", R.string.unica_allow_sdkbypass_title, 0);
            add(extra, "persist.sys.unica.asks", R.string.unica_asks_title, R.string.asks_summary);
            add(extra, "unica_secure_ss", R.string.unica_secure_ss_title, 0);
            add(extra, "unica_ss_detection", R.string.unica_ss_detection_title, 0);
        }

        private PreferenceCategory group(PreferenceScreen s, int title) {
            PreferenceCategory c = new PreferenceCategory(getActivity());
            c.setTitle(title);
            s.addPreference(c);
            return c;
        }

        private void add(PreferenceCategory c, String key, int title, int summary) {
            SwitchPreference p = new SwitchPreference(getActivity());
            p.setKey(key);
            p.setPersistent(false);
            p.setTitle(title);
            if (summary != 0) p.setSummary(summary);
            p.setOnPreferenceChangeListener(this);
            c.addPreference(p);
        }

        @Override public void onResume() {
            super.onResume();
            for (String k : new String[] {"unica_max_refresh_rate", "persist.sys.unica.vulkan", "persist.sys.unica.bootsound", "unica_allow_downgrade",
                    "unica_allow_sdkbypass", "persist.sys.unica.asks", "unica_secure_ss", "unica_ss_detection"})
                ((SwitchPreference) findPreference(k)).setChecked(get(k));
            // Only with Adaptive motion smoothness: at Standard the screen has to stay at 60 Hz
            findPreference("unica_max_refresh_rate").setEnabled(Settings.Secure.getInt(cr(), "refresh_rate_mode", 0) != 0);
        }

        private boolean get(String k) {
            if (k.equals("unica_max_refresh_rate")) return Settings.System.getFloat(cr(), MIN_RATE, 0) > 0;
            if (k.equals("persist.sys.unica.asks")) return !SystemProperties.getBoolean(k, true);   // the switch says "Disable"
            if (k.startsWith("persist.")) return SystemProperties.getBoolean(k, false);
            return Settings.System.getInt(cr(), k, 0) != 0;
        }

        @Override public boolean onPreferenceChange(Preference p, Object value) {
            final String k = p.getKey();
            final boolean on = (Boolean) value;
            if (k.equals("unica_max_refresh_rate")) return Settings.System.putFloat(cr(), MIN_RATE, on ? 120f : 0f);
            if (!k.startsWith("persist.")) return Settings.System.putInt(cr(), k, on ? 1 : 0);
            SystemProperties.set(k, String.valueOf(k.equals("persist.sys.unica.asks") ? !on : on));
            if (!k.equals("persist.sys.unica.bootsound")) askRestart();
            return true;
        }

        private void askRestart() {
            new AlertDialog.Builder(getActivity())
                .setTitle(R.string.unica_dialog_reboot_title)
                .setMessage(R.string.unica_dialog_reboot_msg)
                .setNegativeButton(R.string.unica_dialog_reboot_negative, null)
                .setPositiveButton(R.string.unica_dialog_reboot_positive, (d, w) -> getActivity().getSystemService(PowerManager.class).reboot(null))
                .show();
        }
    }
}
