#!/bin/sh
# Compile Cldif.java with Error Prone (https://errorprone.info/), a
# static analyzer that runs inside javac and reports likely bugs.
#
# Usage, from the repository root (needs JDK 21 or later, curl, and
# sha256sum or shasum):
#
#     sh implementations/java/error-prone.sh
#
# The pinned jars are downloaded once from Maven Central into
# build/error-prone/ (override with ERROR_PRONE_DIR) and checked against
# the SHA-256 digests below before use. Any Error Prone warning, like
# any javac lint warning, fails the build.
#
# DefaultPackage is off: Cldif.java is a single file meant for the Java
# source launcher (java Cldif.java ...), so it has no package.
set -eu

EP_VERSION=2.54.0
EP_SHA256=e0d348616bc1634db1e885406c749462e5dbae3dd88cb9020dad1cb89d0af35d
# The dataflow-errorprone version that Error Prone 2.54.0's POM names.
DATAFLOW_VERSION=3.41.0-eisop1
DATAFLOW_SHA256=10434fba4e53f55fa9c76904cde414b918932548c9dfc4e2d634ac05ff7a7d10

CENTRAL=https://repo1.maven.org/maven2
DIR=${ERROR_PRONE_DIR:-build/error-prone}
EP_JAR=$DIR/error_prone_core-$EP_VERSION-with-dependencies.jar
DATAFLOW_JAR=$DIR/dataflow-errorprone-$DATAFLOW_VERSION.jar

sha256() {
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$1" | cut -d ' ' -f 1
    else
        shasum -a 256 "$1" | cut -d ' ' -f 1
    fi
}

fetch() { # url file sha256
    if [ ! -f "$2" ]; then
        curl -sSfL -o "$2.part" "$1"
        mv "$2.part" "$2"
    fi
    actual=$(sha256 "$2")
    if [ "$actual" != "$3" ]; then
        echo "error-prone.sh: $2 has SHA-256 $actual, expected $3" >&2
        rm -f "$2"
        exit 1
    fi
}

mkdir -p "$DIR"
fetch "$CENTRAL/com/google/errorprone/error_prone_core/$EP_VERSION/error_prone_core-$EP_VERSION-with-dependencies.jar" \
    "$EP_JAR" "$EP_SHA256"
fetch "$CENTRAL/io/github/eisop/dataflow-errorprone/$DATAFLOW_VERSION/dataflow-errorprone-$DATAFLOW_VERSION.jar" \
    "$DATAFLOW_JAR" "$DATAFLOW_SHA256"

# The -J flags open javac's internals to the plugin (JEP 396), as in
# https://errorprone.info/docs/installation ("Command Line"). Error
# Prone refuses to start on JDK 21 without -XDaddTypeAnnotationsToSymbol.
javac \
    -J--add-exports=jdk.compiler/com.sun.tools.javac.api=ALL-UNNAMED \
    -J--add-exports=jdk.compiler/com.sun.tools.javac.file=ALL-UNNAMED \
    -J--add-exports=jdk.compiler/com.sun.tools.javac.main=ALL-UNNAMED \
    -J--add-exports=jdk.compiler/com.sun.tools.javac.model=ALL-UNNAMED \
    -J--add-exports=jdk.compiler/com.sun.tools.javac.parser=ALL-UNNAMED \
    -J--add-exports=jdk.compiler/com.sun.tools.javac.processing=ALL-UNNAMED \
    -J--add-exports=jdk.compiler/com.sun.tools.javac.tree=ALL-UNNAMED \
    -J--add-exports=jdk.compiler/com.sun.tools.javac.util=ALL-UNNAMED \
    -J--add-opens=jdk.compiler/com.sun.tools.javac.code=ALL-UNNAMED \
    -J--add-opens=jdk.compiler/com.sun.tools.javac.comp=ALL-UNNAMED \
    -XDcompilePolicy=simple --should-stop=ifError=FLOW \
    -XDaddTypeAnnotationsToSymbol=true \
    -processorpath "$EP_JAR:$DATAFLOW_JAR" \
    '-Xplugin:ErrorProne -Xep:DefaultPackage:OFF' \
    --release 21 -Xlint:all -Werror \
    -d "$DIR/classes" implementations/java/Cldif.java
echo "Error Prone $EP_VERSION: no findings"
