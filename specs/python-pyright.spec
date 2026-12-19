Name:           python-pyright
Version:        1.1.414
Release:        %autorelease
Summary:        Command line wrapper for pyright

# src/pyright/_mureq.py is 0BSD
# src/pyright/_utils.py is Apache-2.0
# src/pyright/dist/dist/typeshed-fallback is MIT AND Apache-2.0
# bundled npm @yarnpkg/fslib, @yarnpkg/libzip are BSD-2-Clause
# bundled npm smol-toml, source-map are BSD-3-Clause
# bundled npm anymatch, glob-parent are ISC
License:        MIT AND 0BSD AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND ISC
URL:            https://github.com/RobertCraigie/pyright-python
Source0:        %{pypi_source pyright}
# Original TypeScript sources for the pregenerated JavaScript shipped in
# src/pyright/dist/ of Source0.  Not used during the build (see the comment
# below), but included so that the source package contains the preferred form
# for making modifications to every piece of code we ship.
Source1:        https://github.com/microsoft/pyright/archive/refs/tags/%{version}/pyright-typescript-%{version}.tar.gz

# Pregenerated JavaScript, as allowed by the JavaScript packaging guidelines
# when building during the RPM build is a significant hardship.
#
# src/pyright/dist/ is the upstream Microsoft "pyright" npm package: a single
# rspack/webpack bundle (pyright.js, pyright-langserver.js, pyright-internal.js,
# vendor.js) produced by "rspack build -c rspack.config.js --mode production",
# which minifies its output.  Rebuilding it here is not possible today:
#
#  * The bundler itself is unavailable.  Upstream builds with @rspack/core and
#    esbuild-loader; neither rspack, esbuild nor webpack is packaged in Fedora,
#    and they are not pure JavaScript (rspack is Rust, esbuild is Go), so they
#    cannot simply be run from the source tree.
#  * Even compiling with plain tsc (typescript *is* in Fedora) and skipping the
#    bundling step would not help: pyright-internal has 16 direct npm runtime
#    dependencies (~30 transitively, see the bundled() Provides below) --
#    @yarnpkg/fslib, chalk, chokidar, command-line-args, jsonc-parser,
#    smol-toml, source-map-support, tmp, the vscode-languageserver-* family,
#    vscode-uri, ... -- and none of them are packaged in Fedora either.
#  * Koji builds have no network access, so the dependency tree cannot be
#    fetched at build time.
#
# Packaging the full Node.js dependency tree is a prerequisite for building
# from source; until that exists, the pregenerated bundle is shipped as-is.
#
# Consequences, stated explicitly:
#  * The shipped JavaScript is minified.  The guidelines say JavaScript that is
#    not intended for the web MUST NOT be minified; that cannot be satisfied
#    without a bundler, because the non-minified variant is only produced by
#    the same rspack invocation with --mode development.
#  * The .map files next to the bundles are "nosources" source maps: they map
#    the generated code back to pyright-internal/src/*.ts paths but carry no
#    sourcesContent.  Those .ts files are what Source1 provides.

BuildSystem:    pyproject
BuildOption(install):  --assert-license pyright
# nodejs-wheel-binaries is not packaged in Fedora; exclude nodejs and all extras

BuildArch:      noarch
BuildRequires:  %{py3_dist pytest}
BuildRequires:  nodejs


%global _description %{expand:
Pyright for Python is a Python command-line wrapper over pyright, a static type
checker for Python.}

%description %_description

%package -n     python3-pyright
Summary:        %{summary}
# Uses global node binary to run the bundled pyright JS files
Requires:       nodejs
# Bundled Microsoft pyright npm package (compiled JS in src/pyright/dist/)
Provides:       bundled(npm(pyright)) = 1.1.414
# Bundled typeshed type stubs snapshot
Provides:       bundled(python-typeshed) = 0^git289e5d3
# Third-party npm libraries bundled into vendor.js via webpack/rspack
Provides:       bundled(npm(@yarnpkg/fslib)) = 2.10.4
Provides:       bundled(npm(@yarnpkg/libzip)) = 2.3.0
Provides:       bundled(npm(ansi-styles)) = 4.3.0
Provides:       bundled(npm(anymatch)) = 3.1.3
Provides:       bundled(npm(binary-extensions)) = 2.3.0
Provides:       bundled(npm(braces)) = 3.0.3
Provides:       bundled(npm(buffer-from)) = 1.1.2
Provides:       bundled(npm(chalk)) = 4.1.2
Provides:       bundled(npm(chokidar)) = 3.6.0
Provides:       bundled(npm(color-convert)) = 2.0.1
Provides:       bundled(npm(color-name)) = 1.1.4
Provides:       bundled(npm(command-line-args)) = 5.2.1
Provides:       bundled(npm(fill-range)) = 7.1.1
Provides:       bundled(npm(glob-parent)) = 5.1.2
Provides:       bundled(npm(has-flag)) = 4.0.0
Provides:       bundled(npm(is-binary-path)) = 2.1.0
Provides:       bundled(npm(is-extglob)) = 2.1.1
Provides:       bundled(npm(is-glob)) = 4.0.3
Provides:       bundled(npm(is-number)) = 7.0.0
Provides:       bundled(npm(jsonc-parser)) = 3.3.1
Provides:       bundled(npm(lodash.camelcase)) = 4.3.0
Provides:       bundled(npm(normalize-path)) = 3.0.0
Provides:       bundled(npm(picomatch)) = 2.3.2
Provides:       bundled(npm(readdirp)) = 3.6.0
Provides:       bundled(npm(smol-toml)) = 1.7.0
Provides:       bundled(npm(source-map)) = 0.6.1
Provides:       bundled(npm(source-map-support)) = 0.5.21
Provides:       bundled(npm(supports-color)) = 7.2.0
Provides:       bundled(npm(tmp)) = 0.2.7
Provides:       bundled(npm(to-regex-range)) = 5.0.1
Provides:       bundled(npm(tslib)) = 1.14.1
Provides:       bundled(npm(vscode-jsonrpc)) = 9.0.1
Provides:       bundled(npm(vscode-languageserver)) = 10.1.0
Provides:       bundled(npm(vscode-languageserver-protocol)) = 3.18.2
Provides:       bundled(npm(vscode-languageserver-textdocument)) = 1.0.12
Provides:       bundled(npm(vscode-languageserver-types)) = 3.18.0
Provides:       bundled(npm(vscode-uri)) = 3.1.0
# _mureq.py is a modified copy of mureq 0.2.0
Provides:       bundled(python3dist(mureq)) = 0.2.0

%description -n python3-pyright %_description

%prep -a
mv src/pyright/dist/dist/typeshed-fallback/LICENSE LICENSE.typeshed
%check -a
# test_main.py imports tests.utils which is absent from the sdist
# test_node.py needs a conftest.py with a 'node' fixture, also absent from the sdist
%pytest tests/ --ignore=tests/test_main.py --ignore=tests/test_node.py


%files -n python3-pyright -f %{pyproject_files}
%license LICENSE.typeshed
# the file is in pyproject_files but not marked as %%license
%license %{python3_sitelib}/pyright/dist/LICENSE.txt
%{_bindir}/pyright
%{_bindir}/pyright-langserver
%{_bindir}/pyright-python
%{_bindir}/pyright-python-langserver
%doc README.md

%changelog
%autochangelog
