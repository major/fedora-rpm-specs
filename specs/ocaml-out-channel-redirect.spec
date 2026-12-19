%ifnarch %{ocaml_native_compiler}
%global debug_package %{nil}
%endif

%global giturl  https://github.com/hhugo/out-channel-redirect

Name:           ocaml-out-channel-redirect
Version:        0.2
Release:        %autorelease
Summary:        Redirect and capture output written to out channels

License:        MIT
URL:            https://ocaml.org/p/out-channel-redirect
VCS:            git:%{giturl}.git
Source:         %{giturl}/archive/%{version}/out-channel-redirect-%{version}.tar.gz

# OCaml packages not built on i686 since OCaml 5 / Fedora 39.
ExcludeArch:    %{ix86}

BuildSystem:    dune
BuildRequires:  ocaml >= 4.11
BuildRequires:  ocaml-dune >= 3.17

%description
An OCaml library for redirecting and capturing output written to
`out_channel`s, with support for native, JavaScript (`js_of_ocaml`), and
WebAssembly (`wasm_of_ocaml`) targets.

On native, it works by redirecting file descriptors at the OS level (via
dup/dup2), so it captures output from OCaml code as well as C stubs and
foreign calls.  On JavaScript and WebAssembly targets, it redirects at the
channel level using the runtime's channel primitives.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and signature
files for developing applications that use %{name}.

%prep
%autosetup -n out-channel-redirect-%{version}

%check
# The tests require js_of_ocaml, which we do not have in Fedora.
# Skip the tests for now.

%files -f .ofiles
%doc CHANGES.md README.md
%license LICENSE

%files devel -f .ofiles-devel

%changelog
%autochangelog
