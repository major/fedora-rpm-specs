%bcond debug 1
%bcond check 1

%{!?crystal_arches: %global crystal_arches x86_64 aarch64}

%global shard_name tartrazine

Name:           crystal-%{shard_name}
Version:        0.27.2
Release:        %autorelease
Summary:        Fast syntax highlighter for Crystal

# MIT: tartrazine, embedded Chroma lexers and styles, and bundled shards
# baked_file_system, base58, crimage, docopt, hansa, and sixteen.
# BSD-3-Clause: shell completion code in bundled docopt at
# lib/docopt/LICENSE.completion, ported from infi.dot_completion.
License:        MIT AND BSD-3-Clause
URL:            https://github.com/ralsina/tartrazine
Source0:        %{url}/archive/v%{version}/%{shard_name}-%{version}.tar.gz
# Vendored shards archive generated via cr2rpm from Fedora package cr2rpm:
#   spectool -g crystal-tartrazine.spec
#   tar -xzf tartrazine-<version>.tar.gz
#   cr2rpm vendor --install --output tartrazine-<version>-vendor.tar.xz tartrazine-<version>
Source1:        %{shard_name}-%{version}-vendor.tar.xz

ExclusiveArch:  %{crystal_arches}

BuildRequires:  crystal-rpm-macros
BuildRequires:  crystal >= 1.13.0
# Required by compile-time `shards version` macro in src/tartrazine.cr
BuildRequires:  shards

%global _description %{expand:
Tartrazine is a fast syntax highlighter written in Crystal. It supports
multiple output formats including terminal (ANSI), HTML, SVG, JSON, and raster
images (PNG, JPEG, WebP) with a wide variety of themes and language lexers.
}

%description %{_description}

%package -n %{shard_name}
Summary:        %{summary}
Provides:       %{name} = %{version}-%{release}
Provides:       bundled(crystal-shard(baked_file_system)) = 0.11.1
Provides:       bundled(crystal-shard(base58)) = 0.1.0
Provides:       bundled(crystal-shard(crimage)) = 1.0.5
Provides:       bundled(crystal-shard(docopt)) = 1.5.0
Provides:       bundled(crystal-shard(hansa)) = 0.2.1
Provides:       bundled(crystal-shard(sixteen)) = 0.9.0

%description -n %{shard_name} %{_description}

%prep
%crystal_setup -p1 -n %{shard_name}-%{version} -a 1
# Deduplicate byte-identical license texts:
# - lib/hansa/LICENSE and lib/sixteen/LICENSE are identical to LICENSE
# - styles/LICENSE is identical to lexers/LICENSE, installed as LICENSE.chroma
cp -p lexers/LICENSE LICENSE.chroma
cp -p lexers/LICENSE-heuristics LICENSE.lexers-heuristics
cp -p lib/baked_file_system/LICENSE LICENSE.baked_file_system
cp -p lib/base58/LICENSE LICENSE.base58
cp -p lib/crimage/LICENSE LICENSE.crimage
cp -p lib/docopt/LICENSE LICENSE.docopt
cp -p lib/docopt/LICENSE.completion LICENSE.docopt.completion

%build
mkdir -p bin
%crystal_build -o bin/%{shard_name} src/main.cr

%install
%crystal_install -b bin/%{shard_name}

%check
%if %{with check}
bin/%{shard_name} --version
bin/%{shard_name} src/main.cr -f html -o test.html
test -s test.html
bin/%{shard_name} src/main.cr -f terminal >/dev/null
bin/%{shard_name} --list-lexers >/dev/null
bin/%{shard_name} --list-themes >/dev/null
%endif

%files -n %{shard_name}
%license LICENSE
%license LICENSE.chroma
%license LICENSE.lexers-heuristics
%license LICENSE.baked_file_system
%license LICENSE.base58
%license LICENSE.crimage
%license LICENSE.docopt
%license LICENSE.docopt.completion
%doc README.md
%{_bindir}/%{shard_name}

%changelog
%autochangelog
