package android.os;

/** Compile-time stand-in for the hidden Android class; not part of the apk. */
public class SystemProperties {
    public static String get(String k, String d) { throw new RuntimeException(); }
    public static boolean getBoolean(String k, boolean d) { throw new RuntimeException(); }
    public static void set(String k, String v) { throw new RuntimeException(); }
}
