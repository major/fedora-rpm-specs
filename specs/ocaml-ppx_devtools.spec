%ifnarch %{ocaml_native_compiler}
%global debug_package %{nil}
%endif

%global giturl  https://github.com/ocsigen/ppx_devtools

Name:           ocaml-ppx_devtools
Version:        0.1
Release:        %autorelease
Summary:        Lightweight ppxes for conditional compilation and expect tests

License:        LGPL-2.1-or-later
URL:            https://ocsigen.org/
VCS:            git:%{giturl}.git
Source:         %{giturl}/archive/%{version}/ppx_devtools-%{version}.tar.gz

# OCaml packages not built on i686 since OCaml 5 / Fedora 39.
ExcludeArch:    %{ix86}

BuildSystem:    dune
BuildRequires:  ocaml >= 4.13
BuildRequires:  ocaml-dune >= 3.20
BuildRequires:  ocaml-out-channel-redirect-devel
BuildRequires:  ocaml-ppxlib-devel >= 0.33

%description
This package contains two lightweight ppx rewriters, extracted from
js_of_ocaml:

- ppx_devtools-optcomp: compile-time gating of code with `[@if]` attributes
- ppx_devtools-expect: inline expect tests in the style of `ppx_expect`, with
  conditional snapshots.  Tests run natively, and under `js_of_ocaml` and
  `wasm_of_ocaml`.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       ocaml-ppxlib-devel%{?_isa}

%description    devel
The %{name}-devel package contains libraries and signature files for
developing applications that use %{name}.

%prep
%autosetup -n ppx_devtools-%{version}

%files -f .ofiles
%doc CHANGES.md README.md
%license LICENSE

%files devel -f .ofiles-devel

%changelog
%autochangelog
