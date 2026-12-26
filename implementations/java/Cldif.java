/*
 * A second implementation of CLDIF 0.1 and the 0.2 working draft,
 * written from the prose specifications (docs/spec/cldif-0.1.md and,
 * for view documents, Section 14 of docs/spec/cldif-0.2.md) rather than
 * from the Python reference validator. Its purpose is to find places where the spec is
 * unclear: if two independent readings of the text agree on every
 * conformance case, the text is doing its job.
 *
 * One file, no dependencies, Java 21 or later:
 *
 *   java Cldif.java validate [--json] MODEL...  validate models or views (result protocol with --json)
 *   java Cldif.java flatten MODEL               print the flattened model (RFC 8785 form)
 *   java Cldif.java hash MODEL...               print each model's or view's identity
 *   java Cldif.java conformance [SUITE]         run the conformance suite
 *
 * Section numbers in comments refer to the spec.
 *
 * Licensed under the Apache License, Version 2.0 (see LICENSE).
 */

import java.io.IOException;
import java.math.BigDecimal;
import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.BiConsumer;
import java.util.function.Predicate;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class Cldif {

    // ------------------------------------------------------------------
    // JSON values: Map (object), List (array), String, Double, Boolean, NULL
    // ------------------------------------------------------------------

    /** JSON null. */
    static final Object NULL = new Object() {
        @Override public String toString() { return "null"; }
    };

    @SuppressWarnings("unchecked")
    static Map<String, Object> asObject(Object v) { return (Map<String, Object>) v; }

    @SuppressWarnings("unchecked")
    static List<Object> asArray(Object v) { return (List<Object>) v; }

    static boolean isObject(Object v) { return v instanceof Map; }
    static boolean isArray(Object v) { return v instanceof List; }
    static boolean isString(Object v) { return v instanceof String; }

    /** Empty array or object: treated as absent when optional (3.9). */
    static boolean isEmpty(Object v) {
        return (v instanceof Map<?, ?> m && m.isEmpty()) || (v instanceof List<?> l && l.isEmpty());
    }

    /** An optional member, or null if absent or empty (3.9). */
    static Object present(Map<String, Object> obj, String key) {
        Object v = obj.get(key);
        return v == null || isEmpty(v) ? null : v;
    }

    // ------------------------------------------------------------------
    // Strict parsing (3.1): UTF-8 without BOM, RFC 8259, no duplicate
    // keys, I-JSON (no unpaired surrogates, numbers finite as doubles).
    // ------------------------------------------------------------------

    static final class LoadError extends Exception {
        private static final long serialVersionUID = 1L;
        final String code;
        LoadError(String code, String message) { super(message); this.code = code; }
    }

    static final class Parser {
        private final String s;
        private int i;
        private String iJsonProblem; // reported only if the text is well formed
        private String duplicate;    // likewise
        private int depth;           // arrays and objects open at i

        static final int MAX_DEPTH = 64; // Section 3.1 item 5

        private Parser(String s) { this.s = s; }

        static Object parse(byte[] data) throws LoadError {
            if (data.length >= 3 && (data[0] & 0xff) == 0xEF && (data[1] & 0xff) == 0xBB
                    && (data[2] & 0xff) == 0xBF) {
                throw new LoadError("json.parse-error", "the file starts with a byte-order mark");
            }
            String text;
            try {
                text = StandardCharsets.UTF_8.newDecoder()
                        .onMalformedInput(CodingErrorAction.REPORT)
                        .onUnmappableCharacter(CodingErrorAction.REPORT)
                        .decode(ByteBuffer.wrap(data)).toString();
            } catch (CharacterCodingException e) {
                throw new LoadError("json.parse-error", "the file is not valid UTF-8");
            }
            Parser p = new Parser(text);
            p.ws();
            Object value = p.value();
            p.ws();
            if (p.i != p.s.length()) throw p.fail("unexpected text after the value");
            // A duplicate key is found while parsing, but the text must
            // first be known to be JSON; both are parse-stage findings.
            if (p.duplicate != null) {
                throw new LoadError("json.duplicate-key", "repeated key " + quote(p.duplicate));
            }
            if (p.iJsonProblem != null) throw new LoadError("json.not-i-json", p.iJsonProblem);
            return value;
        }

        private LoadError fail(String why) {
            return new LoadError("json.parse-error", why + " at character " + i);
        }

        private void ws() {
            while (i < s.length()) {
                char c = s.charAt(i);
                if (c == ' ' || c == '\t' || c == '\n' || c == '\r') i++;
                else break;
            }
        }

        private Object value() throws LoadError {
            if (i >= s.length()) throw fail("unexpected end of text");
            char c = s.charAt(i);
            return switch (c) {
                case '{' -> object();
                case '[' -> array();
                case '"' -> string();
                case 't' -> literal("true", true);
                case 'f' -> literal("false", false);
                case 'n' -> literal("null", NULL);
                default -> {
                    if (c == '-' || (c >= '0' && c <= '9')) yield number();
                    throw fail("unexpected character");
                }
            };
        }

        private Object literal(String word, Object v) throws LoadError {
            if (!s.startsWith(word, i)) throw fail("unexpected character");
            i += word.length();
            return v;
        }

        // Called on each '[' or '{'. Throwing here, before going deeper,
        // keeps the recursion within MAX_DEPTH + 1 frames.
        private void enter() throws LoadError {
            if (++depth > MAX_DEPTH) {
                throw new LoadError("json.too-deep",
                        "arrays and objects nest more than " + MAX_DEPTH + " levels deep");
            }
        }

        private Map<String, Object> object() throws LoadError {
            i++; // {
            enter();
            Map<String, Object> out = new LinkedHashMap<>();
            ws();
            if (i < s.length() && s.charAt(i) == '}') { i++; depth--; return out; }
            while (true) {
                ws();
                if (i >= s.length() || s.charAt(i) != '"') throw fail("expected a string key");
                String key = string();
                ws();
                if (i >= s.length() || s.charAt(i) != ':') throw fail("expected ':'");
                i++;
                ws();
                Object v = value();
                if (out.containsKey(key) && duplicate == null) duplicate = key;
                out.put(key, v);
                ws();
                if (i >= s.length()) throw fail("unexpected end of text");
                char c = s.charAt(i++);
                if (c == '}') { depth--; return out; }
                if (c != ',') throw fail("expected ',' or '}'");
            }
        }

        private List<Object> array() throws LoadError {
            i++; // [
            enter();
            List<Object> out = new ArrayList<>();
            ws();
            if (i < s.length() && s.charAt(i) == ']') { i++; depth--; return out; }
            while (true) {
                ws();
                out.add(value());
                ws();
                if (i >= s.length()) throw fail("unexpected end of text");
                char c = s.charAt(i++);
                if (c == ']') { depth--; return out; }
                if (c != ',') throw fail("expected ',' or ']'");
            }
        }

        private String string() throws LoadError {
            i++; // opening quote
            StringBuilder b = new StringBuilder();
            while (true) {
                if (i >= s.length()) throw fail("unterminated string");
                char c = s.charAt(i++);
                if (c == '"') break;
                if (c < 0x20) throw fail("control character in a string");
                if (c != '\\') { b.append(c); continue; }
                if (i >= s.length()) throw fail("unterminated escape");
                char e = s.charAt(i++);
                switch (e) {
                    case '"' -> b.append('"');
                    case '\\' -> b.append('\\');
                    case '/' -> b.append('/');
                    case 'b' -> b.append('\b');
                    case 'f' -> b.append('\f');
                    case 'n' -> b.append('\n');
                    case 'r' -> b.append('\r');
                    case 't' -> b.append('\t');
                    case 'u' -> {
                        if (i + 4 > s.length()) throw fail("short \\u escape");
                        int cp = 0;
                        for (int k = 0; k < 4; k++) {
                            int d = Character.digit(s.charAt(i + k), 16);
                            if (d < 0) throw fail("bad \\u escape");
                            cp = cp * 16 + d;
                        }
                        i += 4;
                        b.append((char) cp);
                    }
                    default -> throw fail("bad escape");
                }
            }
            String out = b.toString();
            // Escaped surrogates must pair up; UTF-8 input cannot hold raw ones.
            for (int k = 0; k < out.length(); k++) {
                char c = out.charAt(k);
                if (Character.isHighSurrogate(c) && k + 1 < out.length()
                        && Character.isLowSurrogate(out.charAt(k + 1))) {
                    k++;
                } else if (Character.isSurrogate(c) && iJsonProblem == null) {
                    iJsonProblem = "a string holds an unpaired surrogate";
                }
            }
            return out;
        }

        private Double number() throws LoadError {
            int start = i;
            if (s.charAt(i) == '-') i++;
            if (i >= s.length()) throw fail("bad number");
            if (s.charAt(i) == '0') {
                i++;
            } else if (s.charAt(i) >= '1' && s.charAt(i) <= '9') {
                while (i < s.length() && Character.isDigit(s.charAt(i)) && s.charAt(i) < 128) i++;
            } else {
                throw fail("bad number");
            }
            if (i < s.length() && s.charAt(i) == '.') {
                i++;
                int d = i;
                while (i < s.length() && s.charAt(i) >= '0' && s.charAt(i) <= '9') i++;
                if (i == d) throw fail("bad number");
            }
            if (i < s.length() && (s.charAt(i) == 'e' || s.charAt(i) == 'E')) {
                i++;
                if (i < s.length() && (s.charAt(i) == '+' || s.charAt(i) == '-')) i++;
                int d = i;
                while (i < s.length() && s.charAt(i) >= '0' && s.charAt(i) <= '9') i++;
                if (i == d) throw fail("bad number");
            }
            // Double.parseDouble rounds correctly to the nearest double,
            // which is the I-JSON test of 3.1: the result must be finite.
            double v = Double.parseDouble(s.substring(start, i));
            if (Double.isInfinite(v) && iJsonProblem == null) {
                iJsonProblem = "a number rounds to infinity as a double";
            }
            return v;
        }
    }

    // ------------------------------------------------------------------
    // RFC 8785 serialization (11.2) and SHA-256 identities
    // ------------------------------------------------------------------

    /** ECMAScript Number::toString, as RFC 8785 requires. */
    static String formatNumber(double x) {
        if (Double.isNaN(x) || Double.isInfinite(x)) throw new IllegalArgumentException("not finite");
        if (x == 0) return "0"; // also -0
        String sign = x < 0 ? "-" : "";
        // Since JDK 19, Double.toString gives the shortest decimal that
        // rounds back to x, which is what ECMAScript uses.
        BigDecimal d = new BigDecimal(Double.toString(Math.abs(x))).stripTrailingZeros();
        String digits = d.unscaledValue().toString();
        int k = digits.length();
        int n = k - d.scale(); // x = 0.digits * 10^n
        String body;
        if (k <= n && n <= 21) {
            body = digits + "0".repeat(n - k);
        } else if (0 < n && n <= 21) {
            body = digits.substring(0, n) + "." + digits.substring(n);
        } else if (-6 < n && n <= 0) {
            body = "0." + "0".repeat(-n) + digits;
        } else {
            int e = n - 1;
            String mantissa = k == 1 ? digits : digits.charAt(0) + "." + digits.substring(1);
            body = mantissa + "e" + (e > 0 ? "+" : "-") + Math.abs(e);
        }
        return sign + body;
    }

    static String quote(String v) {
        StringBuilder b = new StringBuilder("\"");
        for (int k = 0; k < v.length(); k++) {
            char c = v.charAt(k);
            switch (c) {
                case '"' -> b.append("\\\"");
                case '\\' -> b.append("\\\\");
                case '\b' -> b.append("\\b");
                case '\f' -> b.append("\\f");
                case '\n' -> b.append("\\n");
                case '\r' -> b.append("\\r");
                case '\t' -> b.append("\\t");
                default -> {
                    if (c < 0x20) b.append(String.format("\\u%04x", (int) c));
                    else b.append(c);
                }
            }
        }
        return b.append('"').toString();
    }

    /**
     * Serialize with RFC 8785 strings and numbers. With sort=true this is
     * the canonical form: members ordered by UTF-16 code units, which is
     * exactly Java's String.compareTo.
     */
    static void write(Object v, boolean sort, StringBuilder out) {
        if (v == NULL) out.append("null");
        else if (v instanceof Boolean bo) out.append(bo ? "true" : "false");
        else if (v instanceof Double d) out.append(formatNumber(d));
        else if (v instanceof String str) out.append(quote(str));
        else if (v instanceof List<?> list) {
            out.append('[');
            for (int k = 0; k < list.size(); k++) {
                if (k > 0) out.append(',');
                write(list.get(k), sort, out);
            }
            out.append(']');
        } else if (v instanceof Map<?, ?> map) {
            List<String> keys = new ArrayList<>();
            for (Object key : map.keySet()) keys.add((String) key);
            if (sort) keys.sort(Comparator.naturalOrder());
            out.append('{');
            for (int k = 0; k < keys.size(); k++) {
                if (k > 0) out.append(',');
                out.append(quote(keys.get(k))).append(':');
                write(map.get(keys.get(k)), sort, out);
            }
            out.append('}');
        } else {
            throw new IllegalArgumentException("not a JSON value: " + v);
        }
    }

    static String canonical(Object v) {
        StringBuilder b = new StringBuilder();
        write(v, true, b);
        return b.toString();
    }

    static String sha256Id(Object v) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(canonical(v).getBytes(StandardCharsets.UTF_8));
            StringBuilder b = new StringBuilder("sha256:");
            for (byte x : digest) b.append(String.format("%02x", x & 0xff));
            return b.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    /** Equality of JSON values: objects ignore member order; numbers as doubles. */
    static boolean jsonEquals(Object a, Object b) {
        if (a instanceof Map<?, ?> ma && b instanceof Map<?, ?> mb) {
            if (!ma.keySet().equals(mb.keySet())) return false;
            for (Object k : ma.keySet()) if (!jsonEquals(ma.get(k), mb.get(k))) return false;
            return true;
        }
        if (a instanceof List<?> la && b instanceof List<?> lb) {
            if (la.size() != lb.size()) return false;
            for (int k = 0; k < la.size(); k++) if (!jsonEquals(la.get(k), lb.get(k))) return false;
            return true;
        }
        if (a instanceof Double da && b instanceof Double db) return da.doubleValue() == db.doubleValue();
        return Objects.equals(a, b);
    }

    // ------------------------------------------------------------------
    // Patterns (2.4, 3.8). Matcher.matches() tests the whole value, as
    // ECMA-262's $ does at the very end.
    // ------------------------------------------------------------------

    static final Pattern VERSION = Pattern.compile("(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)");
    static final Pattern LOCAL_ID = Pattern.compile("[A-Za-z][A-Za-z0-9._-]{0,127}");
    static final Pattern URI_NO_FRAGMENT = Pattern.compile("[A-Za-z][A-Za-z0-9+.-]*:[!-\"$-~]*");
    static final Pattern URI = Pattern.compile("[A-Za-z][A-Za-z0-9+.-]*:[!-~]*");
    static final Pattern DATE = Pattern.compile("[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])");
    static final Pattern INCLUDE_PATH = Pattern.compile(
            "(?![A-Za-z][A-Za-z0-9+.-]*:)[^\\x00-\\x1F\\x7F-\\x9F\\\\/]+(/[^\\x00-\\x1F\\x7F-\\x9F\\\\/]+)*");
    static final Pattern INCLUDE_HASH = Pattern.compile("sha256:[0-9a-f]{64}");
    static final Pattern LANGUAGE = Pattern.compile("[A-Za-z]{1,8}(-[A-Za-z0-9]{1,8})*");
    static final Pattern NAMESPACE = Pattern.compile("[a-z][a-z0-9-]*(\\.[a-z][a-z0-9-]*)+");
    static final Pattern EXTENSION_ROLE = Pattern.compile(
            "[a-z][a-z0-9-]*(\\.[a-z][a-z0-9-]*)+:[A-Za-z][A-Za-z0-9._-]{0,127}");
    static final Pattern COLOR = Pattern.compile("#[0-9A-Fa-f]{6}");
    static final Set<String> CORE_ROLES = Set.of("stock", "exogenous", "goal", "policy");

    static boolean matches(Pattern p, Object v) { return v instanceof String s && p.matcher(s).matches(); }

    static boolean reservedNamespace(String ns) { return ns.equals("cldif") || ns.startsWith("cldif."); }

    // ------------------------------------------------------------------
    // Findings and pointers (12.3)
    // ------------------------------------------------------------------

    record Finding(String code, String file, String pointer, String message) {
        Map<String, Object> toJson() {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("code", code);
            m.put("file", file);
            m.put("pointer", pointer == null ? NULL : pointer);
            m.put("message", message);
            return m;
        }
    }

    /** RFC 6901 pointer from unescaped tokens. */
    static String ptr(Object... tokens) {
        StringBuilder b = new StringBuilder();
        for (Object t : tokens) b.append('/').append(t.toString().replace("~", "~0").replace("/", "~1"));
        return b.toString();
    }

    /** Order strings by code point, as 9.4, 9.5 and 12.4 require. */
    static final Comparator<String> BY_CODE_POINT = (a, b) -> {
        int[] x = a.codePoints().toArray();
        int[] y = b.codePoints().toArray();
        return Arrays.compare(x, y);
    };

    // ------------------------------------------------------------------
    // The schema stage, written from the member tables of Sections 3-10.
    // Every failure is schema.invalid (12.1). Pointers are given but are
    // not compared by the conformance suite.
    // ------------------------------------------------------------------

    static final class Schema {
        final List<String[]> failures = new ArrayList<>(); // {pointer, message}

        void bad(String pointer, String message) { failures.add(new String[] {pointer, message}); }

        /** Members allowed in an object; reports the others (3.5). */
        boolean closed(Map<String, Object> obj, String at, String... allowed) {
            Set<String> ok = Set.of(allowed);
            boolean fine = true;
            for (String k : obj.keySet()) {
                if (!ok.contains(k)) { bad(at + ptr(k), "unknown member " + quote(k)); fine = false; }
            }
            return fine;
        }

        Map<String, Object> object(Object v, String at) {
            if (isObject(v)) return asObject(v);
            bad(at, "must be an object");
            return null;
        }

        void string(Object v, String at) { if (!isString(v)) bad(at, "must be a string"); }

        void nonEmptyString(Object v, String at) {
            if (!(v instanceof String s) || s.isEmpty()) bad(at, "must be a non-empty string");
        }

        void pattern(Object v, Pattern p, String at, String what) {
            if (!matches(p, v)) bad(at, "must be " + what);
        }

        void oneOf(Object v, String at, String... values) {
            if (!(v instanceof String s) || !Arrays.asList(values).contains(s)) {
                bad(at, "must be one of " + String.join(", ", values));
            }
        }

        /** An array whose items pass `item`; optionally unique. */
        List<Object> array(Object v, String at, boolean unique, java.util.function.BiConsumer<Object, String> item) {
            if (!isArray(v)) { bad(at, "must be an array"); return null; }
            List<Object> list = asArray(v);
            for (int k = 0; k < list.size(); k++) item.accept(list.get(k), at + ptr(k));
            if (unique) {
                for (int a = 0; a < list.size(); a++) {
                    for (int b = a + 1; b < list.size(); b++) {
                        if (jsonEquals(list.get(a), list.get(b))) { bad(at, "items must be unique"); return list; }
                    }
                }
            }
            return list;
        }

        void file(Map<String, Object> f) {
            closed(f, "", "cldif", "uri", "metadata", "includes", "nodes", "links", "loops", "extensions");
            // cldif was checked before the schema was chosen (3.3).
            if (f.containsKey("uri")) pattern(f.get("uri"), URI_NO_FRAGMENT, "/uri", "an absolute URI without a fragment");
            if (f.containsKey("metadata")) metadata(f.get("metadata"));
            if (f.containsKey("includes")) {
                array(f.get("includes"), "/includes", false, this::include);
            }
            collection(f, "nodes", this::node);
            collection(f, "links", this::link);
            collection(f, "loops", this::loop);
            if (f.containsKey("extensions")) extensions(f.get("extensions"), "/extensions");
        }

        void collection(Map<String, Object> f, String name, java.util.function.BiConsumer<Map<String, Object>, String> element) {
            if (!f.containsKey(name)) return;
            Map<String, Object> c = object(f.get(name), ptr(name));
            if (c == null) return;
            for (Map.Entry<String, Object> e : c.entrySet()) {
                String at = ptr(name, e.getKey());
                if (!matches(LOCAL_ID, e.getKey())) bad(at, "is not a valid local ID (4.1)");
                Map<String, Object> el = object(e.getValue(), at);
                if (el != null) element.accept(el, at);
            }
        }

        void metadata(Object v) {
            Map<String, Object> m = object(v, "/metadata");
            if (m == null) return;
            closed(m, "/metadata", "title", "description", "version", "authors", "created", "modified", "license",
                    "language");
            if (m.containsKey("title")) nonEmptyString(m.get("title"), "/metadata/title");
            for (String k : List.of("description", "version", "license")) {
                if (m.containsKey(k)) string(m.get(k), ptr("metadata", k));
            }
            if (m.containsKey("authors")) array(m.get("authors"), "/metadata/authors", false, this::string);
            for (String k : List.of("created", "modified")) {
                if (m.containsKey(k)) pattern(m.get(k), DATE, ptr("metadata", k), "a date YYYY-MM-DD");
            }
            if (m.containsKey("language")) {
                pattern(m.get("language"), LANGUAGE, "/metadata/language", "a BCP 47 language tag (5)");
            }
        }

        void include(Object v, String at) {
            Map<String, Object> e = object(v, at);
            if (e == null) return;
            closed(e, at, "path", "hash");
            if (!e.containsKey("path")) bad(at, "an include entry needs a path");
            else pattern(e.get("path"), INCLUDE_PATH, at + "/path", "a relative path with / separators");
            if (e.containsKey("hash")) pattern(e.get("hash"), INCLUDE_HASH, at + "/hash", "sha256: and 64 lowercase hex digits");
        }

        void extensions(Object v, String at) {
            Map<String, Object> e = object(v, at);
            if (e == null) return;
            // Keys are namespaces, checked in the model stage (10.2, D30).
            for (Map.Entry<String, Object> x : e.entrySet()) object(x.getValue(), at + ptr(x.getKey()));
        }

        void provenance(Object v, String at) {
            Map<String, Object> p = object(v, at);
            if (p == null) return;
            closed(p, at, "addedBy", "addedOn", "reviewedBy", "status");
            if (p.containsKey("addedBy")) string(p.get("addedBy"), at + "/addedBy");
            if (p.containsKey("reviewedBy")) string(p.get("reviewedBy"), at + "/reviewedBy");
            if (p.containsKey("addedOn")) pattern(p.get("addedOn"), DATE, at + "/addedOn", "a date YYYY-MM-DD");
            if (p.containsKey("status")) oneOf(p.get("status"), at + "/status", "draft", "reviewed", "disputed");
        }

        void tags(Object v, String at) {
            array(v, at, true, (t, a) -> pattern(t, LOCAL_ID, a, "a tag (local ID grammar)"));
        }

        void node(Map<String, Object> n, String at) {
            closed(n, at, "label", "description", "roles", "tags", "sameAs", "provenance", "extensions");
            if (!n.containsKey("label")) bad(at, "a node needs a label");
            else nonEmptyString(n.get("label"), at + "/label");
            if (n.containsKey("description")) string(n.get("description"), at + "/description");
            // Role names are checked in the model stage (6.3, D37).
            if (n.containsKey("roles")) array(n.get("roles"), at + "/roles", true, this::string);
            if (n.containsKey("tags")) tags(n.get("tags"), at + "/tags");
            if (n.containsKey("sameAs")) {
                array(n.get("sameAs"), at + "/sameAs", true, (u, a) -> pattern(u, URI, a, "an absolute URI"));
            }
            if (n.containsKey("provenance")) provenance(n.get("provenance"), at + "/provenance");
            if (n.containsKey("extensions")) extensions(n.get("extensions"), at + "/extensions");
        }

        void link(Map<String, Object> l, String at) {
            closed(l, at, "source", "target", "polarity", "ambiguity", "delay", "delayDetail", "mechanism",
                    "confidence", "strength", "evidence", "provenance", "tags", "moderatedBy", "extensions");
            for (String k : List.of("source", "target")) {
                if (!l.containsKey(k)) bad(at, "a link needs a " + k);
                else pattern(l.get(k), LOCAL_ID, at + "/" + k, "a node ID");
            }
            if (!l.containsKey("polarity")) bad(at, "a link needs a polarity (7.4)");
            else oneOf(l.get("polarity"), at + "/polarity", "+", "-", "unknown", "ambiguous");
            if (l.containsKey("ambiguity")) {
                Map<String, Object> a = object(l.get("ambiguity"), at + "/ambiguity");
                if (a != null && !a.isEmpty()) { // {} counts as absent (3.9)
                    String aa = at + "/ambiguity";
                    closed(a, aa, "reason", "dependsOn", "note");
                    if (!a.containsKey("reason")) bad(aa, "an ambiguity needs a reason");
                    else oneOf(a.get("reason"), aa + "/reason", "regime-dependent", "opposing-mechanisms", "interaction");
                    if (a.containsKey("dependsOn")) {
                        array(a.get("dependsOn"), aa + "/dependsOn", true, (d, p) -> pattern(d, LOCAL_ID, p, "a node ID"));
                    }
                    if (a.containsKey("note")) string(a.get("note"), aa + "/note");
                }
            }
            if (l.containsKey("delay") && !(l.get("delay") instanceof Boolean)) bad(at + "/delay", "must be a boolean");
            if (l.containsKey("delayDetail")) {
                Map<String, Object> d = object(l.get("delayDetail"), at + "/delayDetail");
                if (d != null && !d.isEmpty()) {
                    String dd = at + "/delayDetail";
                    closed(d, dd, "magnitude", "timeScale");
                    if (!d.containsKey("magnitude")) bad(dd, "a delay detail needs a magnitude");
                    else oneOf(d.get("magnitude"), dd + "/magnitude", "short", "medium", "long");
                    if (d.containsKey("timeScale")) string(d.get("timeScale"), dd + "/timeScale");
                }
            }
            if (l.containsKey("mechanism")) string(l.get("mechanism"), at + "/mechanism");
            if (l.containsKey("confidence")) oneOf(l.get("confidence"), at + "/confidence", "low", "medium", "high");
            if (l.containsKey("strength")) oneOf(l.get("strength"), at + "/strength", "weak", "moderate", "strong");
            if (l.containsKey("evidence")) {
                array(l.get("evidence"), at + "/evidence", false, (ev, p) -> {
                    Map<String, Object> e = object(ev, p);
                    if (e == null) return;
                    closed(e, p, "type", "ref", "note");
                    if (!e.containsKey("type")) bad(p, "evidence needs a type");
                    else oneOf(e.get("type"), p + "/type", "citation", "data", "expert", "interview", "other");
                    if (e.containsKey("ref")) string(e.get("ref"), p + "/ref");
                    if (e.containsKey("note")) string(e.get("note"), p + "/note");
                });
            }
            if (l.containsKey("provenance")) provenance(l.get("provenance"), at + "/provenance");
            if (l.containsKey("tags")) tags(l.get("tags"), at + "/tags");
            if (l.containsKey("moderatedBy")) {
                array(l.get("moderatedBy"), at + "/moderatedBy", true, (d, p) -> pattern(d, LOCAL_ID, p, "a node ID"));
            }
            if (l.containsKey("extensions")) extensions(l.get("extensions"), at + "/extensions");
        }

        void loop(Map<String, Object> l, String at) {
            closed(l, at, "links", "label", "description", "polarity", "extensions");
            if (!l.containsKey("links")) bad(at, "a loop needs links");
            else array(l.get("links"), at + "/links", false, (x, p) -> pattern(x, LOCAL_ID, p, "a link ID"));
            if (l.containsKey("label")) nonEmptyString(l.get("label"), at + "/label");
            if (l.containsKey("description")) string(l.get("description"), at + "/description");
            if (l.containsKey("polarity")) {
                oneOf(l.get("polarity"), at + "/polarity", "reinforcing", "balancing", "unknown", "ambiguous");
            }
            if (l.containsKey("extensions")) extensions(l.get("extensions"), at + "/extensions");
        }

        /** A view file (14.1, 14.2). */
        void view(Map<String, Object> v) {
            closed(v, "", "cldif", "kind", "model", "metadata", "include", "exclude", "boundaryLinks", "styles",
                    "elementStyles", "positions", "loopPositions", "extensions");
            if (!"view".equals(v.get("kind"))) bad("/kind", "must be \"view\" (14.1)");
            if (!v.containsKey("model")) {
                bad("", "a view needs a model (14.3)");
            } else {
                Map<String, Object> m = object(v.get("model"), "/model");
                if (m != null) {
                    closed(m, "/model", "path", "hash");
                    if (!m.containsKey("path")) bad("/model", "a model reference needs a path");
                    else pattern(m.get("path"), INCLUDE_PATH, "/model/path", "a relative path with / separators");
                    if (m.containsKey("hash")) {
                        pattern(m.get("hash"), INCLUDE_HASH, "/model/hash", "sha256: and 64 lowercase hex digits");
                    }
                }
            }
            if (v.containsKey("metadata")) {
                Map<String, Object> m = object(v.get("metadata"), "/metadata");
                if (m != null) {
                    closed(m, "/metadata", "title", "description");
                    if (m.containsKey("title")) nonEmptyString(m.get("title"), "/metadata/title");
                    if (m.containsKey("description")) string(m.get("description"), "/metadata/description");
                }
            }
            for (String k : List.of("include", "exclude")) {
                if (v.containsKey(k)) array(v.get(k), ptr(k), false, this::selector);
            }
            if (v.containsKey("boundaryLinks")) oneOf(v.get("boundaryLinks"), "/boundaryLinks", "hide", "ghost");
            if (v.containsKey("styles")) {
                array(v.get("styles"), "/styles", false, (r, at) -> {
                    Map<String, Object> rule = object(r, at);
                    if (rule == null) return;
                    closed(rule, at, "match", "style", "description");
                    if (!rule.containsKey("match")) bad(at, "a style rule needs match");
                    else selector(rule.get("match"), at + "/match");
                    if (!rule.containsKey("style")) bad(at, "a style rule needs style");
                    else style(rule.get("style"), at + "/style");
                    if (rule.containsKey("description")) string(rule.get("description"), at + "/description");
                });
            }
            keyed(v, "elementStyles", this::style);
            keyed(v, "positions", this::position);
            keyed(v, "loopPositions", this::position);
            if (v.containsKey("extensions")) extensions(v.get("extensions"), "/extensions");
        }

        /** An object keyed by element ID (14.7, 14.9); IDs are checked in the view checks. */
        void keyed(Map<String, Object> v, String name, BiConsumer<Object, String> value) {
            if (!v.containsKey(name)) return;
            Map<String, Object> m = object(v.get(name), ptr(name));
            if (m == null) return;
            for (Map.Entry<String, Object> e : m.entrySet()) {
                String at = ptr(name, e.getKey());
                if (!matches(LOCAL_ID, e.getKey())) bad(at, "is not a valid local ID (4.1)");
                value.accept(e.getValue(), at);
            }
        }

        static final List<String> SELECTOR_MEMBERS = List.of("ids", "loops", "roles", "tags", "idPrefix");

        /** Exactly one member, an array of one or more strings (14.4). */
        void selector(Object v, String at) {
            Map<String, Object> sel = object(v, at);
            if (sel == null) return;
            closed(sel, at, SELECTOR_MEMBERS.toArray(new String[0]));
            if (sel.size() != 1) bad(at, "a selector has exactly one member (14.4)");
            for (String kind : SELECTOR_MEMBERS) {
                if (!sel.containsKey(kind)) continue;
                String a = at + ptr(kind);
                boolean ids = kind.equals("ids") || kind.equals("loops") || kind.equals("tags");
                List<Object> items = array(sel.get(kind), a, false, (x, p) -> {
                    if (ids) pattern(x, LOCAL_ID, p, "an ID or tag (local ID grammar)");
                    else if (kind.equals("idPrefix")) string(x, p); // "" matches everything (14.4, D63.3)
                    else nonEmptyString(x, p);
                });
                if (items != null && items.isEmpty()) bad(a, "needs at least one string (14.4)");
            }
        }

        /** A style object (14.7). */
        void style(Object v, String at) {
            Map<String, Object> st = object(v, at);
            if (st == null) return;
            closed(st, at, "shape", "color", "emphasis", "curvature", "label", "extensions");
            if (st.containsKey("shape")) oneOf(st.get("shape"), at + "/shape", "plain", "box", "ellipse");
            if (st.containsKey("color")) pattern(st.get("color"), COLOR, at + "/color", "# and six hexadecimal digits");
            if (st.containsKey("emphasis")) oneOf(st.get("emphasis"), at + "/emphasis", "normal", "strong", "muted");
            if (st.containsKey("curvature")
                    && !(st.get("curvature") instanceof Double c && c >= -1 && c <= 1)) {
                bad(at + "/curvature", "must be a number from -1 to 1 (14.8)");
            }
            if (st.containsKey("label")) nonEmptyString(st.get("label"), at + "/label");
            if (st.containsKey("extensions")) extensions(st.get("extensions"), at + "/extensions");
        }

        /** {"x": number, "y": number} (14.9). */
        void position(Object v, String at) {
            Map<String, Object> p = object(v, at);
            if (p == null) return;
            closed(p, at, "x", "y");
            for (String k : List.of("x", "y")) {
                if (!p.containsKey(k)) bad(at, "a position needs " + k);
                else if (!(p.get(k) instanceof Double)) bad(at + "/" + k, "must be a number");
            }
        }
    }

    // ------------------------------------------------------------------
    // Files on disk (9.3): exact names, no symbolic links out of the root
    // ------------------------------------------------------------------

    static final class OutsideRoot extends Exception {
        private static final long serialVersionUID = 1L;
    }

    static final class NotFound extends Exception {
        private static final long serialVersionUID = 1L;
    }

    /** A file, or a directory on its path, that exists but cannot be read (9.3 item 6, D54). */
    static final class Unreadable extends Exception {
        private static final long serialVersionUID = 1L;
    }

    /** Normalize an include path against the including file's path (9.3). */
    static String normalize(String including, String raw) throws OutsideRoot {
        List<String> out = new ArrayList<>(Arrays.asList(including.split("/", -1)));
        out.remove(out.size() - 1); // the including file's own name
        for (String seg : raw.split("/", -1)) {
            if (seg.equals(".")) continue;
            if (seg.equals("..")) {
                if (out.isEmpty()) throw new OutsideRoot();
                out.remove(out.size() - 1);
            } else {
                out.add(seg);
            }
        }
        return String.join("/", out);
    }

    static final class Disk {
        final Path root;
        final Path realRoot;

        Disk(Path root) throws IOException {
            this.root = root;
            this.realRoot = root.toRealPath();
        }

        byte[] read(String norm) throws OutsideRoot, NotFound, Unreadable, IOException {
            Path current = root;
            for (String seg : norm.split("/", -1)) {
                String[] names = current.toFile().list();
                if (names == null && Files.isDirectory(current)) throw new Unreadable();
                // Compare with the stored names, exactly (9.3 item 4).
                if (names == null || !Arrays.asList(names).contains(seg)) throw new NotFound();
                current = current.resolve(seg);
                if (Files.isSymbolicLink(current) && !current.toRealPath().startsWith(realRoot)) {
                    throw new OutsideRoot();
                }
            }
            if (!current.toRealPath().startsWith(realRoot)) throw new OutsideRoot();
            if (!Files.isRegularFile(current)) throw new NotFound();
            try {
                return Files.readAllBytes(current);
            } catch (IOException e) {
                throw new Unreadable();
            }
        }
    }

    // ------------------------------------------------------------------
    // Validation (Section 12)
    // ------------------------------------------------------------------

    static final class Result {
        final List<Finding> errors = new ArrayList<>();
        final List<Finding> warnings = new ArrayList<>();
        Map<String, Object> flattened;
        Map<String, Object> view; // the root file, when it is a view (14)
        Selection selection; // what a valid view draws (14.4-14.6)

        boolean valid() { return errors.isEmpty(); }

        /** A valid model's identity (11.2) or a valid view's (14.12); null if invalid. */
        String hash() {
            if (view != null) return valid() ? sha256Id(normalizeView(view)) : null;
            return flattened == null ? null : sha256Id(flattened);
        }

        Map<String, Object> toJson() {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("valid", valid());
            List<Object> e = new ArrayList<>();
            for (Finding f : errors) e.add(f.toJson());
            List<Object> w = new ArrayList<>();
            for (Finding f : warnings) w.add(f.toJson());
            m.put("errors", e);
            m.put("warnings", w);
            m.put("flattened", flattened == null ? NULL : flattened);
            String h = hash();
            m.put("hash", h == null ? NULL : h);
            if (view != null) m.put("selection", selection == null ? NULL : selection.toJson());
            return m;
        }
    }

    record Def(String file, String collection, Map<String, Object> element) {}

    static final List<String> COLLECTIONS = List.of("links", "loops", "nodes"); // sorted by name (9.5)
    static final List<String> ROOT_ONLY = List.of("uri", "metadata", "extensions");

    static final class Run {
        final Disk disk;
        String rootName; // the model's root file; for a view, the file its model path names
        String rootVersion;
        Map<String, Map<String, Def>> resolved; // set by model(): collection -> ID -> definition
        final Result result = new Result();
        final Map<String, Map<String, Object>> loaded = new LinkedHashMap<>(); // null value: failed
        final Set<Set<String>> reportedCycles = new HashSet<>();

        Run(Disk disk, String rootName) { this.disk = disk; this.rootName = rootName; }

        void error(String code, String file, String pointer, String message) {
            result.errors.add(new Finding(code, file, pointer, message));
        }

        void warn(String code, String file, String pointer, String message) {
            result.warnings.add(new Finding(code, file, pointer, message));
        }

        /** Parse and schema stages for a root file (3.1, 3.3, 12.1). */
        Map<String, Object> load(String norm, byte[] data) { return load(norm, data, false, null); }

        /**
         * Parse and schema stages for one file. A fragment must be a model
         * file (14.1). namedByView is the view whose model path names this
         * file: it must have no kind member (14.3, D62).
         */
        Map<String, Object> load(String norm, byte[] data, boolean fragment, String namedByView) {
            Object value;
            try {
                value = Parser.parse(data);
            } catch (LoadError e) {
                error(e.code, norm, null, e.getMessage());
                return null;
            }
            if (!isObject(value)) {
                error("schema.invalid", norm, "", "a CLDIF file must be a JSON object");
                return null;
            }
            Map<String, Object> f = asObject(value);
            Object version = f.get("cldif");
            if (!matches(VERSION, version)) {
                error("schema.invalid", norm, "/cldif", "cldif must be a version string such as \"0.1\"");
                return null;
            }
            if (!version.equals("0.1") && !version.equals("0.2")) {
                error("version.unsupported", norm, "/cldif", "this implementation supports 0.1 and 0.2");
                return null;
            }
            if (namedByView != null && f.containsKey("kind")) {
                error("view.model-not-a-model", namedByView, "/model/path", norm + " has a kind member, so it is not a model");
                return null;
            }
            Schema schema = new Schema();
            // 14.1: a 0.2 file with kind is a view; 0.1 has no views, and a
            // fragment is always a model file, so there kind is unknown (3.5).
            if (version.equals("0.2") && f.containsKey("kind") && !fragment) schema.view(f);
            else schema.file(f);
            if (!schema.failures.isEmpty()) {
                for (String[] fail : schema.failures) error("schema.invalid", norm, fail[0], fail[1]);
                return null;
            }
            return f;
        }

        /** The include stage, depth first (9.3, 9.4, 9.7). */
        void visit(String norm, Map<String, Object> f, List<String> chain, List<Integer> edges) {
            if (chain.isEmpty()) {
                rootVersion = (String) f.get("cldif");
            } else {
                for (String member : ROOT_ONLY) {
                    if (present(f, member) != null) {
                        error("include.document-member-in-fragment", norm, ptr(member),
                                member + " may appear only in the root file");
                    }
                }
                String version = (String) f.get("cldif");
                if (!versionsAgree(rootVersion, version)) {
                    error("include.version-mismatch", norm, "/cldif",
                            "version " + version + " does not agree with the root's " + rootVersion);
                }
            }
            Object includes = present(f, "includes");
            if (includes == null) return;
            List<Object> entries = asArray(includes);
            for (int k = 0; k < entries.size(); k++) {
                Map<String, Object> entry = asObject(entries.get(k));
                String path = (String) entry.get("path");
                String at = ptr("includes", k);
                String target;
                try {
                    target = normalize(norm, path);
                } catch (OutsideRoot e) {
                    error("include.outside-root", norm, at, path + " leaves the root directory");
                    continue;
                }
                List<String> files = new ArrayList<>(chain);
                files.add(norm);
                List<Integer> via = new ArrayList<>(edges);
                via.add(k);
                int back = files.indexOf(target);
                if (back >= 0) {
                    cycle(files.subList(back, files.size()), via.subList(back, via.size()));
                    continue;
                }
                Map<String, Object> data;
                boolean fresh = false;
                if (loaded.containsKey(target)) {
                    data = loaded.get(target);
                } else {
                    byte[] raw;
                    try {
                        raw = disk.read(target);
                    } catch (OutsideRoot e) {
                        error("include.outside-root", norm, at, path + " leads outside the root directory");
                        continue;
                    } catch (NotFound | IOException e) {
                        error("include.not-found", norm, at, "no file is named exactly " + target);
                        continue;
                    } catch (Unreadable e) {
                        error("include.unreadable", norm, at, target + " exists but cannot be read");
                        continue;
                    }
                    data = load(target, raw, true, null);
                    loaded.put(target, data);
                    fresh = true;
                }
                if (data != null && entry.containsKey("hash") && !sha256Id(data).equals(entry.get("hash"))) {
                    error("include.hash-mismatch", norm, ptr("includes", k, "hash"),
                            target + " does not match its pinned hash");
                }
                if (fresh && data != null) visit(target, data, files, via);
            }
        }

        /** Report a cycle in its first file by code point, at its edge onward (9.4). */
        void cycle(List<String> files, List<Integer> edges) {
            Set<String> key = new HashSet<>(files);
            if (!reportedCycles.add(key)) return;
            int first = 0;
            for (int k = 1; k < files.size(); k++) {
                if (BY_CODE_POINT.compare(files.get(k), files.get(first)) < 0) first = k;
            }
            error("include.cycle", files.get(first), ptr("includes", edges.get(first)),
                    "includes form a cycle: " + String.join(" -> ", files) + " -> " + files.get(0));
        }

        /** The model stage (Sections 4.1, 6, 7, 8, 10.2). */
        void model() {
            Map<String, List<Def>> defs = new TreeMap<>(BY_CODE_POINT);
            for (Map.Entry<String, Map<String, Object>> e : loaded.entrySet()) {
                for (String c : COLLECTIONS) {
                    Object coll = e.getValue().get(c);
                    if (coll == null) continue;
                    for (Map.Entry<String, Object> el : asObject(coll).entrySet()) {
                        defs.computeIfAbsent(el.getKey(), x -> new ArrayList<>())
                                .add(new Def(e.getKey(), c, asObject(el.getValue())));
                    }
                }
            }
            // collection -> ID -> definition used for the other checks
            Map<String, Map<String, Def>> model = new HashMap<>();
            for (String c : COLLECTIONS) model.put(c, new TreeMap<>(BY_CODE_POINT));
            for (Map.Entry<String, List<Def>> e : defs.entrySet()) {
                List<Def> places = e.getValue();
                places.sort(Comparator.comparing(Def::file, BY_CODE_POINT).thenComparing(Def::collection));
                for (int k = 1; k < places.size(); k++) {
                    Def d = places.get(k);
                    error("model.duplicate-id", d.file(), ptr(d.collection(), e.getKey()),
                            e.getKey() + " is also defined in " + places.get(0).file());
                }
                for (Def d : places) model.get(d.collection()).putIfAbsent(e.getKey(), d);
            }
            resolved = model;
            Map<String, Object> root = loaded.get(rootName);
            namespaces(rootName, "", present(root, "extensions"));
            Map<String, Def> nodes = model.get("nodes");
            Map<String, Def> links = model.get("links");
            Map<String, Def> loops = model.get("loops");

            Set<Object> targets = new HashSet<>();
            for (Def l : links.values()) targets.add(l.element().get("target"));
            Map<String, String> labels = new HashMap<>();
            for (Map.Entry<String, Def> e : nodes.entrySet()) {
                String id = e.getKey();
                Def d = e.getValue();
                Map<String, Object> n = d.element();
                Object roles = present(n, "roles");
                List<Object> roleList = roles == null ? List.of() : asArray(roles);
                for (int k = 0; k < roleList.size(); k++) {
                    String role = (String) roleList.get(k);
                    if (!validRole(role)) {
                        error("node.invalid-role", d.file(), ptr("nodes", id, "roles", k),
                                quote(role) + " is not a core role or a permitted extension role");
                    }
                }
                String label = (String) n.get("label");
                if (labels.containsKey(label)) {
                    warn("node.duplicate-label", d.file(), ptr("nodes", id), "label also used by " + labels.get(label));
                } else {
                    labels.put(label, id);
                }
                if (roleList.contains("exogenous") && targets.contains(id)) {
                    warn("node.exogenous-has-inputs", d.file(), ptr("nodes", id), id + " is exogenous but has inputs");
                }
                namespaces(d.file(), ptr("nodes", id), present(n, "extensions"));
            }

            for (Map.Entry<String, Def> e : links.entrySet()) {
                String id = e.getKey();
                Def d = e.getValue();
                Map<String, Object> l = d.element();
                for (String end : List.of("source", "target")) {
                    if (!nodes.containsKey((String) l.get(end))) {
                        error("link.unknown-endpoint", d.file(), ptr("links", id, end), end + " is not a node");
                    }
                }
                Object amb = present(l, "ambiguity");
                if (amb != null) {
                    Map<String, Object> a = asObject(amb);
                    if (!"ambiguous".equals(l.get("polarity"))) {
                        error("link.ambiguity-without-ambiguous", d.file(), ptr("links", id),
                                "ambiguity needs polarity \"ambiguous\"");
                    }
                    Object dep = present(a, "dependsOn");
                    if (dep != null) {
                        if (!"interaction".equals(a.get("reason"))) {
                            error("link.depends-on-without-interaction", d.file(),
                                    ptr("links", id, "ambiguity", "dependsOn"), "dependsOn needs reason \"interaction\"");
                        }
                        List<Object> deps = asArray(dep);
                        for (int k = 0; k < deps.size(); k++) {
                            if (!nodes.containsKey((String) deps.get(k))) {
                                error("link.depends-on-unknown-node", d.file(),
                                        ptr("links", id, "ambiguity", "dependsOn", k), deps.get(k) + " is not a node");
                            }
                        }
                    }
                    if ("opposing-mechanisms".equals(a.get("reason"))) {
                        warn("link.opposing-mechanisms-unsplit", d.file(), ptr("links", id), "consider parallel links");
                    }
                }
                Object moderators = present(l, "moderatedBy");
                if (moderators != null) {
                    List<Object> mods = asArray(moderators);
                    for (int k = 0; k < mods.size(); k++) {
                        if (!nodes.containsKey((String) mods.get(k))) {
                            error("link.moderated-by-unknown-node", d.file(),
                                    ptr("links", id, "moderatedBy", k), mods.get(k) + " is not a node");
                        }
                    }
                }
                if (present(l, "delayDetail") != null && !Boolean.TRUE.equals(l.get("delay"))) {
                    error("link.delay-detail-without-delay", d.file(), ptr("links", id), "delayDetail needs delay true");
                }
                namespaces(d.file(), ptr("links", id), present(l, "extensions"));
            }

            Map<Set<String>, String> firstWith = new HashMap<>();
            for (Map.Entry<String, Def> e : loops.entrySet()) { // in code point order of ID
                String id = e.getKey();
                Def d = e.getValue();
                Map<String, Object> loop = d.element();
                String at = ptr("loops", id);
                namespaces(d.file(), at, present(loop, "extensions"));
                List<Object> members = asArray(loop.get("links"));
                if (members.isEmpty()) {
                    error("loop.empty", d.file(), at, "a named loop needs at least one link");
                    continue;
                }
                boolean unknown = false;
                for (int k = 0; k < members.size(); k++) {
                    if (!links.containsKey((String) members.get(k))) {
                        error("loop.unknown-link", d.file(), ptr("loops", id, "links", k), members.get(k) + " is not a link");
                        unknown = true;
                    }
                }
                if (unknown) continue;
                List<Map<String, Object>> chain = new ArrayList<>();
                for (Object m : members) chain.add(links.get((String) m).element());
                boolean closed = true;
                for (int k = 0; k < chain.size(); k++) {
                    Object to = chain.get(k).get("target");
                    Object from = chain.get((k + 1) % chain.size()).get("source");
                    if (!to.equals(from)) closed = false;
                }
                if (!closed) {
                    error("loop.not-closed", d.file(), at, "the links do not join into a closed cycle");
                    continue;
                }
                Set<Object> sources = new HashSet<>();
                for (Map<String, Object> l : chain) sources.add(l.get("source"));
                if (sources.size() != chain.size()) {
                    error("loop.not-elementary", d.file(), at, "the loop visits a node twice");
                    continue;
                }
                polarity(d.file(), at, loop, chain);
                Set<String> cycle = new HashSet<>();
                for (Object m : members) cycle.add((String) m);
                if (firstWith.containsKey(cycle)) {
                    warn("loop.duplicate-cycle", d.file(), at, "same cycle as " + firstWith.get(cycle));
                } else {
                    firstWith.put(cycle, id);
                }
            }
            if (result.valid()) result.flattened = flatten(root, model);
        }

        /** 9.6: below 1.0 the same major and minor version; from 1.0 the same major. */
        static boolean versionsAgree(String root, String other) {
            Matcher a = VERSION.matcher(root);
            Matcher b = VERSION.matcher(other);
            if (!a.matches() || !b.matches()) return false;
            if (a.group(1).equals("0") || b.group(1).equals("0")) {
                return a.group(1).equals(b.group(1)) && a.group(2).equals(b.group(2));
            }
            return a.group(1).equals(b.group(1));
        }

        static boolean validRole(String role) {
            if (CORE_ROLES.contains(role)) return true;
            if (!EXTENSION_ROLE.matcher(role).matches()) return false;
            return !reservedNamespace(role.substring(0, role.indexOf(':')));
        }

        void namespaces(String file, String base, Object extensions) {
            if (extensions == null) return;
            for (String key : asObject(extensions).keySet()) {
                if (!NAMESPACE.matcher(key).matches() || reservedNamespace(key)) {
                    error("extension.invalid-namespace", file, base + ptr("extensions", key),
                            quote(key) + " is not a valid or permitted namespace");
                }
            }
        }

        /** 8.5: derive, then compare with any assertion. */
        void polarity(String file, String at, Map<String, Object> loop, List<Map<String, Object>> chain) {
            List<Object> signs = new ArrayList<>();
            for (Map<String, Object> l : chain) signs.add(l.get("polarity"));
            String derived;
            if (signs.contains("unknown")) derived = "unknown";
            else if (signs.contains("ambiguous")) derived = "ambiguous";
            else derived = signs.stream().filter("-"::equals).count() % 2 == 0 ? "reinforcing" : "balancing";
            Object asserted = loop.get("polarity");
            boolean definite = derived.equals("reinforcing") || derived.equals("balancing");
            String msg = "asserted " + asserted + ", derived " + derived;
            if ("reinforcing".equals(asserted) || "balancing".equals(asserted)) {
                if (definite && !derived.equals(asserted)) error("loop.polarity-mismatch", file, at, msg);
                else if (!definite) warn("loop.polarity-unverifiable", file, at, msg);
            } else if ("ambiguous".equals(asserted)) {
                if (definite) error("loop.polarity-mismatch", file, at, msg);
                else if (derived.equals("unknown")) warn("loop.polarity-unverifiable", file, at, msg);
            }
        }
    }

    // ------------------------------------------------------------------
    // Flattening (11.1)
    // ------------------------------------------------------------------

    /** Drop optional core members that are empty, recursively; never inside a namespace's value. */
    static Map<String, Object> prune(Map<String, Object> obj, Set<String> required) {
        Map<String, Object> out = new LinkedHashMap<>();
        for (Map.Entry<String, Object> e : obj.entrySet()) {
            Object v = e.getValue();
            if (e.getKey().equals("extensions") && isObject(v)) {
                v = new LinkedHashMap<>(asObject(v)); // namespace values unchanged
            } else if (isObject(v)) {
                v = prune(asObject(v), Set.of());
            }
            if (isEmpty(v) && !required.contains(e.getKey())) continue;
            out.put(e.getKey(), v);
        }
        return out;
    }

    /** Arrays whose order means nothing; flattening sorts them (11.1, D51). */
    static final List<String> ORDER_FREE = List.of("roles", "tags", "sameAs", "moderatedBy");

    /** Sort strings by UTF-16 code units, which is what String.compareTo does. */
    static List<Object> sortedStrings(List<?> items) {
        List<String> strings = new ArrayList<>();
        for (Object o : items) strings.add((String) o);
        strings.sort(null);
        return new ArrayList<>(strings);
    }

    static Map<String, Object> flatten(Map<String, Object> root, Map<String, Map<String, Def>> model) {
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("cldif", root.get("cldif"));
        for (String member : ROOT_ONLY) {
            Object v = root.get(member);
            if (v == null) continue;
            Object pruned = isObject(v) && !member.equals("extensions") ? prune(asObject(v), Set.of())
                    : isObject(v) ? new LinkedHashMap<>(asObject(v)) : v;
            if (!isEmpty(pruned)) out.put(member, pruned);
        }
        for (String c : COLLECTIONS) {
            Map<String, Object> elements = new LinkedHashMap<>();
            for (Map.Entry<String, Def> e : model.get(c).entrySet()) {
                Map<String, Object> el = prune(e.getValue().element(), c.equals("loops") ? Set.of("links") : Set.of());
                if (c.equals("links") && Boolean.FALSE.equals(el.get("delay"))) el.remove("delay"); // the default
                if (c.equals("loops") && "unknown".equals(el.get("polarity"))) el.remove("polarity"); // D51
                for (String k : ORDER_FREE) {
                    if (el.get(k) instanceof List<?> list) el.put(k, sortedStrings(list));
                }
                if (el.get("ambiguity") instanceof Map<?, ?> amb && amb.get("dependsOn") instanceof List<?> deps) {
                    Map<String, Object> a = new LinkedHashMap<>(asObject(amb));
                    a.put("dependsOn", sortedStrings(deps));
                    el.put("ambiguity", a);
                }
                elements.put(e.getKey(), el);
            }
            if (!elements.isEmpty()) out.put(c, elements);
        }
        return out;
    }

    static Result validate(Path rootFile) throws IOException {
        Path dir = rootFile.toAbsolutePath().getParent();
        String name = rootFile.getFileName().toString();
        Run run = new Run(new Disk(dir), name);
        byte[] raw = Files.readAllBytes(rootFile);
        Map<String, Object> data = run.load(name, raw);
        if (data != null && data.containsKey("kind")) {
            validateView(run, name, data);
            return run.result;
        }
        run.loaded.put(name, data);
        if (data != null) run.visit(name, data, List.of(), List.of());
        if (run.result.valid()) run.model();
        return run.result;
    }

    // ------------------------------------------------------------------
    // Views (Section 14)
    // ------------------------------------------------------------------

    /** What a view draws (14.4-14.6). */
    record Selection(Set<String> nodes, Set<String> links, Set<String> boundaryLinks, Set<String> ghosts,
            Set<String> loops) {
        static List<Object> sorted(Set<String> ids) {
            List<String> list = new ArrayList<>(ids);
            list.sort(BY_CODE_POINT);
            return new ArrayList<>(list);
        }

        Map<String, Object> toJson() {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("nodes", sorted(nodes));
            m.put("links", sorted(links));
            m.put("boundaryLinks", sorted(boundaryLinks));
            m.put("ghosts", sorted(ghosts));
            m.put("loops", sorted(loops));
            return m;
        }
    }

    /**
     * 14.12, D63.1: a view without its empty optional arrays and objects (at
     * any depth, never inside a namespace's value; a rule's style is
     * required) and without the default "boundaryLinks": "hide". Nothing is sorted.
     */
    static Map<String, Object> normalizeView(Map<String, Object> view) {
        Map<String, Object> out = asObject(normalized(view, ""));
        if ("hide".equals(out.get("boundaryLinks"))) out.remove("boundaryLinks");
        return out;
    }

    static Object normalized(Object v, String key) {
        if (isObject(v)) {
            if (key.equals("extensions")) return new LinkedHashMap<>(asObject(v));
            Map<String, Object> out = new LinkedHashMap<>();
            for (Map.Entry<String, Object> e : asObject(v).entrySet()) {
                Object n = normalized(e.getValue(), e.getKey());
                if (isEmpty(n) && !e.getKey().equals("style")) continue;
                out.put(e.getKey(), n);
            }
            return out;
        }
        if (isArray(v)) {
            List<Object> out = new ArrayList<>();
            for (Object item : asArray(v)) out.add(normalized(item, ""));
            return out;
        }
        return v;
    }

    /** 14.3: validate the model the view names, then the view against it. */
    static void validateView(Run run, String viewFile, Map<String, Object> view) {
        run.result.view = view;
        Map<String, Object> ref = asObject(view.get("model"));
        String path = (String) ref.get("path");
        String at = "/model/path";
        String target;
        byte[] raw;
        try {
            target = normalize(viewFile, path);
            raw = run.disk.read(target);
        } catch (OutsideRoot e) {
            run.error("include.outside-root", viewFile, at, path + " leaves the root directory");
            return;
        } catch (NotFound | IOException e) {
            run.error("include.not-found", viewFile, at, "no file is named exactly " + path);
            return;
        } catch (Unreadable e) {
            run.error("include.unreadable", viewFile, at, path + " exists but cannot be read");
            return;
        }
        Map<String, Object> data = run.load(target, raw, false, viewFile);
        run.loaded.put(target, data);
        if (data == null) return;
        run.rootName = target;
        run.visit(target, data, List.of(), List.of());
        if (!run.result.valid()) return;
        run.model();
        Map<String, Object> flat = run.result.flattened;
        run.result.flattened = null; // a view has no flattened form
        if (flat == null) return;
        Object pin = ref.get("hash");
        if (pin != null && !pin.equals(sha256Id(flat))) {
            run.warn("view.model-changed", viewFile, "/model/hash", "the model no longer has the pinned identity");
        }
        ViewCheck check = new ViewCheck(run, viewFile, view);
        check.references();
        if (!run.result.valid()) return;
        Selection selection = check.select();
        check.warnings(selection);
        run.result.selection = selection;
    }

    static final class ViewCheck {
        final Run run;
        final String file;
        final Map<String, Object> view;
        final Map<String, Def> nodes;
        final Map<String, Def> links;
        final Map<String, Def> loops;

        ViewCheck(Run run, String file, Map<String, Object> view) {
            this.run = run;
            this.file = file;
            this.view = view;
            nodes = run.resolved.get("nodes");
            links = run.resolved.get("links");
            loops = run.resolved.get("loops");
        }

        static List<Object> items(Object v) { return v == null ? List.of() : asArray(v); }

        /** Every selector, keyed by its pointer: include, exclude, then each style rule's match. */
        Map<String, Map<String, Object>> selectors() {
            Map<String, Map<String, Object>> out = new LinkedHashMap<>();
            for (String member : List.of("include", "exclude")) {
                List<Object> list = items(present(view, member));
                for (int k = 0; k < list.size(); k++) out.put(ptr(member, k), asObject(list.get(k)));
            }
            List<Object> rules = items(present(view, "styles"));
            for (int k = 0; k < rules.size(); k++) {
                out.put(ptr("styles", k, "match"), asObject(asObject(rules.get(k)).get("match")));
            }
            return out;
        }

        String end(String link, String which) { return (String) links.get(link).element().get(which); }

        List<Object> loopLinks(String loop) { return asArray(loops.get(loop).element().get("links")); }

        /** view.unknown-reference (14.4, 14.7, 14.9) and namespaces (10.2). */
        void references() {
            for (Map.Entry<String, Map<String, Object>> e : selectors().entrySet()) {
                List<Object> ids = items(e.getValue().get("ids"));
                for (int k = 0; k < ids.size(); k++) {
                    String id = (String) ids.get(k);
                    if (!nodes.containsKey(id) && !links.containsKey(id)) {
                        run.error("view.unknown-reference", file, e.getKey() + ptr("ids", k),
                                quote(id) + " is not a node or link of the model");
                    }
                }
                List<Object> named = items(e.getValue().get("loops"));
                for (int k = 0; k < named.size(); k++) {
                    String id = (String) named.get(k);
                    if (!loops.containsKey(id)) {
                        run.error("view.unknown-reference", file, e.getKey() + ptr("loops", k),
                                quote(id) + " is not a named loop of the model");
                    }
                }
            }
            keyed("elementStyles", id -> nodes.containsKey(id) || links.containsKey(id), "a node or link");
            keyed("positions", nodes::containsKey, "a node");
            keyed("loopPositions", loops::containsKey, "a named loop");
            // Section 10 applies to every extensions object of a view (14.2, 14.7).
            run.namespaces(file, "", present(view, "extensions"));
            List<Object> rules = items(present(view, "styles"));
            for (int k = 0; k < rules.size(); k++) {
                Map<String, Object> style = asObject(asObject(rules.get(k)).get("style"));
                run.namespaces(file, ptr("styles", k, "style"), present(style, "extensions"));
            }
            Object styles = present(view, "elementStyles");
            if (styles != null) {
                for (Map.Entry<String, Object> e : asObject(styles).entrySet()) {
                    run.namespaces(file, ptr("elementStyles", e.getKey()), present(asObject(e.getValue()), "extensions"));
                }
            }
        }

        void keyed(String member, Predicate<String> known, String what) {
            Object m = present(view, member);
            if (m == null) return;
            for (String key : asObject(m).keySet()) {
                if (!known.test(key)) {
                    run.error("view.unknown-reference", file, ptr(member, key), quote(key) + " is not " + what + " of the model");
                }
            }
        }

        static boolean hasAny(Map<String, Object> element, String member, List<Object> values) {
            for (Object x : items(present(element, member))) {
                if (values.contains(x)) return true;
            }
            return false;
        }

        /** The nodes and links one selector matches (14.4). */
        Set<String> match(Map<String, Object> selector) {
            Set<String> out = new HashSet<>();
            for (Map.Entry<String, Object> only : selector.entrySet()) {
                List<Object> values = asArray(only.getValue());
                switch (only.getKey()) {
                    case "ids" -> { for (Object v : values) out.add((String) v); }
                    case "loops" -> {
                        for (Object loop : values) {
                            for (Object l : loopLinks((String) loop)) {
                                out.add((String) l);
                                out.add(end((String) l, "source"));
                                out.add(end((String) l, "target"));
                            }
                        }
                    }
                    case "roles" -> {
                        for (Map.Entry<String, Def> n : nodes.entrySet()) {
                            if (hasAny(n.getValue().element(), "roles", values)) out.add(n.getKey());
                        }
                    }
                    case "tags" -> {
                        for (Map<String, Def> c : List.of(nodes, links)) {
                            for (Map.Entry<String, Def> x : c.entrySet()) {
                                if (hasAny(x.getValue().element(), "tags", values)) out.add(x.getKey());
                            }
                        }
                    }
                    case "idPrefix" -> {
                        for (Map<String, Def> c : List.of(nodes, links)) {
                            for (String id : c.keySet()) {
                                for (Object prefix : values) {
                                    if (id.startsWith((String) prefix)) out.add(id);
                                }
                            }
                        }
                    }
                    default -> throw new IllegalStateException("unknown selector " + only.getKey());
                }
            }
            return out;
        }

        Set<String> matchAll(String member) {
            Set<String> out = new HashSet<>();
            for (Object s : items(present(view, member))) out.addAll(match(asObject(s)));
            return out;
        }

        /** 14.4 steps 1-5, 14.5 and 14.6. */
        Selection select() {
            Set<String> included;
            if (present(view, "include") == null) {
                included = new HashSet<>(nodes.keySet());
                included.addAll(links.keySet());
            } else {
                included = matchAll("include");
            }
            for (String id : new ArrayList<>(included)) {
                if (links.containsKey(id)) {
                    included.add(end(id, "source"));
                    included.add(end(id, "target"));
                }
            }
            Set<String> excluded = matchAll("exclude");
            Set<String> selected = new HashSet<>();
            for (String id : included) {
                if (nodes.containsKey(id) && !excluded.contains(id)) selected.add(id);
            }
            boolean ghost = "ghost".equals(view.get("boundaryLinks"));
            Set<String> drawn = new HashSet<>();
            Set<String> boundary = new HashSet<>();
            Set<String> ghosts = new HashSet<>();
            for (String id : links.keySet()) {
                if (excluded.contains(id)) continue;
                String source = end(id, "source");
                String target = end(id, "target");
                boolean in = selected.contains(source);
                boolean out = selected.contains(target);
                if (in && out) {
                    drawn.add(id);
                } else if (ghost && in != out) { // exactly one end selected: a boundary link
                    String outside = in ? target : source;
                    if (!excluded.contains(outside)) {
                        boundary.add(id);
                        ghosts.add(outside);
                    }
                }
            }
            Set<String> icons = new HashSet<>();
            for (String loop : loops.keySet()) {
                boolean all = true;
                for (Object l : loopLinks(loop)) {
                    String id = (String) l;
                    all &= drawn.contains(id) && selected.contains(end(id, "source"))
                            && selected.contains(end(id, "target"));
                }
                if (all) icons.add(loop);
            }
            return new Selection(selected, drawn, boundary, ghosts, icons);
        }

        boolean partial(Selection s, String loop) {
            if (s.loops().contains(loop)) return false;
            for (Object l : loopLinks(loop)) {
                if (s.links().contains(l) || s.boundaryLinks().contains(l)) return true;
            }
            return false;
        }

        /** view.empty (14.4), view.partial-loop (14.6), view.unused-position (14.9). */
        void warnings(Selection s) {
            if (s.nodes().isEmpty()) run.warn("view.empty", file, "", "no node is selected");
            for (Map.Entry<String, Map<String, Object>> e : selectors().entrySet()) {
                List<Object> named = items(e.getValue().get("loops"));
                for (int k = 0; k < named.size(); k++) {
                    if (partial(s, (String) named.get(k))) {
                        run.warn("view.partial-loop", file, e.getKey() + ptr("loops", k),
                                named.get(k) + " is partly drawn, without its icon");
                    }
                }
            }
            Object loopPositions = present(view, "loopPositions");
            if (loopPositions != null) {
                for (String loop : asObject(loopPositions).keySet()) {
                    if (partial(s, loop)) {
                        run.warn("view.partial-loop", file, ptr("loopPositions", loop), loop + " is partly drawn, without its icon");
                    }
                    if (!s.loops().contains(loop)) {
                        run.warn("view.unused-position", file, ptr("loopPositions", loop), "the icon of " + loop + " is not drawn");
                    }
                }
            }
            Object positions = present(view, "positions");
            if (positions != null) {
                for (String node : asObject(positions).keySet()) {
                    if (!s.nodes().contains(node) && !s.ghosts().contains(node)) {
                        run.warn("view.unused-position", file, ptr("positions", node), node + " is neither selected nor a ghost");
                    }
                }
            }
        }
    }

    // ------------------------------------------------------------------
    // Conformance runner (conformance/README.md)
    // ------------------------------------------------------------------

    static Object readJson(Path p) throws IOException, LoadError { return Parser.parse(Files.readAllBytes(p)); }

    static String key(Map<String, Object> f) {
        Object p = f.get("pointer");
        return f.get("code") + " " + f.get("file") + " " + (p == null || p == NULL ? "-" : p);
    }

    static List<String> compare(Map<String, Object> c, Path caseDir, Result result) throws IOException, LoadError {
        Map<String, Object> expect = asObject(c.get("expect"));
        Map<String, Object> out = result.toJson();
        List<String> problems = new ArrayList<>();
        boolean expectValid = (Boolean) expect.get("valid");
        if (result.valid() != expectValid) problems.add("expected valid=" + expectValid + ", got " + result.valid());
        List<Object> expected = expect.containsKey("errors") ? asArray(expect.get("errors")) : List.of();
        List<Object> features = asArray(c.get("features"));
        if (features.contains("multi-fault")) {
            Set<String> got = new HashSet<>();
            for (Object e : asArray(out.get("errors"))) got.add(key(asObject(e)));
            Set<String> want = new HashSet<>();
            for (Object e : expected) want.add(key(asObject(e)));
            if (!got.equals(want)) problems.add("errors " + got + " differ from " + want);
        } else if (!expectValid) {
            if (result.errors.isEmpty()) problems.add("expected an error, got none");
            for (Finding f : result.errors) {
                boolean ok = false;
                for (Object e : expected) {
                    Map<String, Object> x = asObject(e);
                    if (x.get("code").equals(f.code()) && x.get("file").equals(f.file())
                            && (!x.containsKey("pointer") || x.get("pointer").equals(f.pointer()))) {
                        ok = true;
                    }
                }
                if (!ok) problems.add("unexpected error " + f.code() + " " + f.file() + " " + f.pointer() + ": " + f.message());
            }
        }
        if (expectValid || expect.containsKey("warnings")) {
            List<String> got = new ArrayList<>();
            for (Object w : asArray(out.get("warnings"))) got.add(key(asObject(w)));
            List<String> want = new ArrayList<>();
            if (expect.containsKey("warnings")) for (Object w : asArray(expect.get("warnings"))) want.add(key(asObject(w)));
            got.sort(null);
            want.sort(null);
            if (!got.equals(want)) problems.add("warnings " + got + " differ from " + want);
        }
        if (expect.containsKey("flattened")) {
            Object wanted = readJson(caseDir.resolve((String) expect.get("flattened")));
            if (result.flattened == null || !jsonEquals(result.flattened, wanted)) {
                problems.add("flattened model differs from " + expect.get("flattened"));
            }
        }
        // D47: compared when the case gives a hash; this implementation always does.
        if (expect.containsKey("hash") && result.hash() != null && !result.hash().equals(expect.get("hash"))) {
            problems.add("hash " + result.hash() + " differs from " + expect.get("hash"));
        }
        if (expect.containsKey("selection")) {
            Object got = result.selection == null ? null : result.selection.toJson();
            if (got == null || !jsonEquals(got, expect.get("selection"))) {
                problems.add("selection " + (got == null ? "none" : canonical(got)) + " differs from "
                        + canonical(expect.get("selection")));
            }
        }
        return problems;
    }

    // Features of cases this implementation cannot run yet: none, now that
    // it supports 0.2 and views. A later feature it lacks would go here.
    static final Set<String> FEATURES_UNSUPPORTED = Set.of();

    static int conformance(Path suite) throws IOException, LoadError {
        Map<String, Object> index = asObject(readJson(suite.resolve("index.json")));
        int passed = 0;
        int skipped = 0;
        List<Object> ids = asArray(index.get("cases"));
        for (Object id : ids) {
            Path dir = suite.resolve("cases").resolve((String) id);
            Map<String, Object> c = asObject(readJson(dir.resolve("case.json")));
            boolean unsupported = false;
            for (Object f : asArray(c.get("features"))) unsupported |= FEATURES_UNSUPPORTED.contains(f);
            if (unsupported) {
                skipped++;
                continue;
            }
            Result r = validate(dir.resolve("files").resolve((String) c.get("root")));
            List<String> problems = compare(c, dir, r);
            if (problems.isEmpty()) {
                passed++;
            } else {
                System.out.println("FAIL " + id);
                for (String p : problems) System.out.println("  " + p);
            }
        }
        int ran = ids.size() - skipped;
        System.out.println(passed + " of " + ran + " cases passed"
                + (skipped > 0 ? ", " + skipped + " skipped (features not supported yet)" : ""));
        return passed == ran ? 0 : 1;
    }

    // ------------------------------------------------------------------
    // Command line
    // ------------------------------------------------------------------

    static void printFindings(Result r) {
        for (Finding f : r.errors) {
            System.out.println("error: " + f.code() + " at " + f.file()
                    + (f.pointer() == null ? "" : "#" + f.pointer()) + ": " + f.message());
        }
        for (Finding f : r.warnings) {
            System.out.println("warning: " + f.code() + " at " + f.file()
                    + (f.pointer() == null ? "" : "#" + f.pointer()) + ": " + f.message());
        }
    }

    static int run(String[] args) throws Exception {
        String usage = "usage: java Cldif.java validate [--json] MODEL... | flatten MODEL"
                + " | hash MODEL... | conformance [SUITE]";
        if (args.length == 0) {
            System.err.println(usage);
            return 2;
        }
        String command = args[0];
        if (command.equals("conformance")) {
            return conformance(Path.of(args.length > 1 ? args[1] : "conformance"));
        }
        boolean json = args.length > 1 && command.equals("validate") && args[1].equals("--json");
        List<String> models = Arrays.asList(args).subList(json ? 2 : 1, args.length);
        boolean many = command.equals("hash") || json;
        if (models.isEmpty() || (models.size() > 1 && !many)
                || !List.of("validate", "flatten", "hash").contains(command)) {
            System.err.println(usage);
            return 2;
        }
        // With several models, --json prints one result per line, and
        // hash prints one line per model ("invalid" for an invalid one).
        int status = 0;
        for (String name : models) {
            Path model = Path.of(name);
            if (!Files.isRegularFile(model)) {
                System.err.println("cldif: cannot read root file " + model);
                return 2;
            }
            Result r = validate(model);
            if (command.equals("flatten") && r.view != null) {
                System.err.println("cldif: a view has no flattened form; flatten its model instead");
                return 2;
            }
            if (!r.valid()) status = 1;
            if (json) {
                StringBuilder b = new StringBuilder();
                write(r.toJson(), false, b);
                System.out.println(b);
            } else if (command.equals("validate")) {
                printFindings(r);
                System.out.println(r.valid() ? "valid" : "invalid");
                System.out.println("Note: a valid model is internally consistent. Validation does not"
                        + " show that its links exist or that their polarities are right.");
            } else if (!r.valid()) {
                if (models.size() > 1) System.out.println("invalid");
                else printFindings(r);
            } else {
                System.out.println(command.equals("hash") ? r.hash() : canonical(r.flattened));
            }
        }
        return status;
    }

    public static void main(String[] args) throws Exception {
        // Nesting is limited to Parser.MAX_DEPTH, so the default stack is enough.
        int status;
        try {
            status = run(args);
        } catch (Exception e) {
            System.err.println("cldif: " + e);
            status = 2;
        }
        System.exit(status);
    }
}
