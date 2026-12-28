%global npm_name @earendil-works/pi-coding-agent

Name:           pi-coding-agent
Version:        1.12.0
Release:        %autorelease
Summary:        An open source coding agent

License:        MIT AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND ISC AND BlueOak-1.0.0 AND 0BSD AND CC-BY-SA-4.0 AND CC0-1.0
# To add a LICENSE file to the project
# https://github.com/badlogic/pi-mono/issues/4215
# MIT is mentioned in the README.md
#
# see license-checker.txt for a breakdown of the depend projects
URL:            https://github.com/earendil-works/pi
# ./fetch.py <version>
#   (npm pack + strip per exclude.json + deterministic repack; the
#    plain-named tarball is the modified Source0, the registry original is
#    kept alongside as -original.tgz for reference)
# output is in fetch_work_dir
Source0:        earendil-works-pi-coding-agent-%{version}.tgz
# cd fetch_work_dir
# nodejs-packaging-bundler @earendil-works/pi-coding-agent <version> \
#   earendil-works-pi-coding-agent-<version>.tgz
Source1:        @earendil-works-pi-coding-agent-%{version}-nm-prod.tgz
Source2:        @earendil-works-pi-coding-agent-%{version}-bundled-licenses.txt

# npm i -g license-checker
# (in installed rpm dir run) license-checker 
Source10:       license-checker.txt
# The fetch script and what part of pi package we exclude
Source11:       fetch.py
Source12:       exclude.json


BuildArch:      noarch
ExclusiveArch:  x86_64 aarch64

BuildRequires:  nodejs-devel
BuildRequires:  fdupes

Requires:       nodejs
# Some common tools pi is expecting
Requires:       binutils
Requires:       ccache
Requires:       clang
Requires:       cmake
Requires:       curl
Requires:       git-core
Requires:       jq
Requires:       nodejs-npm
Requires:       pnpm
Requires:       ripgrep
Requires:       rsync
#
# Linters
# shell scripts
Requires:       ShellCheck
# python
Requires:       black
Requires:       python3-flake8
Requires:       python3-pylint
# docker
Requires:       hadolint
# rpm
Requires:       rpmlint
# xml
Requires:       libxml2
# text
Requires:       R-hunspell
Requires:       codespell
Requires:       proselint
# html
Requires:       tidy

%description
Pi is a minimal terminal coding harness. Adapt pi to your workflows,
not the other way around, without having to fork and modify pi internals.
Extend it with TypeScript Extensions, Skills, Prompt Templates, and
Themes. Put your extensions, skills, prompt templates, and themes in Pi
Packages and share them with others via npm or git.

Pi ships with powerful defaults but skips features like sub agents and
plan mode. Instead, you can ask pi to build what you want or install a
third party pi package that matches your workflow.

Pi runs in four modes: interactive, print or JSON, RPC for process
integration, and an SDK for embedding in your own apps.
See openclaw/openclaw for a real-world SDK integration.

%prep
%setup -q -n package

cp -p %{SOURCE2} %{name}-%{version}-bundled-licenses.txt

tar xfz %{SOURCE1}
mkdir -p node_modules
pushd node_modules
ln -s ../node_modules_prod/* .
ln -s ../node_modules_prod/.bin .
popd

# Strip out examples
rm -rf examples

# remove zero length files
find . -size 0 -type f -print0 | xargs -0 rm -f

# remove hidden things
# pi-coding-agent.noarch: W: hidden-file-or-dir /usr/lib/node_modules/
#  @mariozechner/pi-coding-agent/node_modules_prod/socks/.eslintrc.cjs
N=".bin .claude .editorconfig .eslintrc .eslintrc.cjs .eslintrc.js .eslintignore .github \
   .gitkeep .history .keep .jscs.json .jshintrc .npmignore .nvmrc \
   .package-lock.json .prettierignore .prettierrc .prettierrc.json .prettierrc.yaml .travis.yml"
for n in $N; do
    find . -name ${n} -print0 | xargs -0 rm -rf
done

# remove devel things
# pi-coding-agent.noarch: W: devel-file-in-non-devel-package /usr/lib/node_modules/
#   @mariozechner/pi-coding-agent/node_modules_prod/@tootallnate/quickjs-emscripten/c/interface.c
find . -name 'interface.c' -print0 | xargs -0 rm -rf

# remove some binaries
rm -rf node_modules_prod/@earendil-works/pi-tui/native
rm -f node_modules_prod/@silvia-odwyer/photon-node/photon_rs_bg.wasm
rm -f node_modules_prod/esbuild/bin/esbuild
rm -f node_modules_prod/esbuild/lib/downloaded-@esbuild-linux-x64-esbuild
# wayward *.so's
find . -name '*.so' -print0 | xargs -0 rm -rf

# make some scripts executable
chmod a+x dist/bun/cli.d.ts
chmod a+x dist/bun/cli.js
chmod a+x dist/cli.d.ts
chmod a+x dist/rpc-entry.d.ts
chmod a+x node_modules_prod/@earendil-works/pi-ai/dist/cli.d.ts
chmod a+x node_modules_prod/marked/bin/main.js

# remove some execute permisions
chmod a-x node_modules_prod/@aws-sdk/types/package.json

%build
#nothing to do

%install
mkdir -p %{buildroot}%{nodejs_sitelib}/%{npm_name}
cp -pr * %{buildroot}%{nodejs_sitelib}/%{npm_name}/

mkdir -p %{buildroot}%{_bindir}
pushd %{buildroot}%{_bindir}
ln -s ../lib/node_modules/%{npm_name}/dist/cli.js pi
popd

# cleanup dupes
%fdupes %{buildroot}

%files
%license README.md %{name}-%{version}-bundled-licenses.txt
%doc README.md
%dir %{nodejs_sitelib}/@earendil-works
%{nodejs_sitelib}/%{npm_name}
%{_bindir}/pi

%changelog
%autochangelog
