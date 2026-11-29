Name:           perl-ZMQ-FFI
Version:        1.19
Release:        1%{?dist}
Summary:        Version agnostic Perl bindings for zeromq using ffi

License:        GPL-1.0-or-later OR Artistic-1.0-Perl
Url:            https://metacpan.org/release/ZMQ-FFI
Source0:        https://cpan.metacpan.org/authors/id/G/GH/GHENRY/ZMQ-FFI-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  make
BuildRequires:  perl-generators
BuildRequires:  perl-interpreter
BuildRequires:  perl(AnyEvent)
BuildRequires:  perl(List::Util)
BuildRequires:  perl(Math::BigInt) >= 1.997
BuildRequires:  perl(POSIX)
BuildRequires:  perl(Sub::Override)
BuildRequires:  perl(Test::Deep)
BuildRequires:  perl(Test::Exception)
BuildRequires:  perl(Test::More)
BuildRequires:  perl(Test::NoWarnings)
BuildRequires:  perl(Test::Warnings)
BuildRequires:  perl(Time::HiRes)
BuildRequires:  perl(lib)
BuildRequires:  perl(locale)
BuildRequires:  perl(utf8)
BuildRequires:  perl(ExtUtils::MakeMaker)
BuildRequires:  perl(FFI::CheckLib) >= 0.28
BuildRequires:  perl(FFI::Platypus) >= 0.86
BuildRequires:  zeromq < 5
# Tests BuildRequires
BuildRequires:  perl(Sub::Exporter)
BuildRequires:  perl(Import::Into)
BuildRequires:  perl(Try::Tiny)
BuildRequires:  perl(Moo)
BuildRequires:  perl(namespace::clean)
BuildRequires:  perl(Sys::SigAction)
Requires:       zeromq < 5

%description
ZMQ::FFI exposes a high-level, transparent, OO interface to ZeroMQ,
independent of the underlying libzmq version. Where semantics differ, it
dispatches to the appropriate backend automatically. Because it uses FFI,
there is no dependency on XS or compilation.

%prep
%setup -q -n ZMQ-FFI-%{version}

%build
perl Makefile.PL INSTALLDIRS=vendor NO_PACKLIST=1 NO_PERLLOCAL=1 OPTIMIZE="%{optflags}"
%{make_build}

%install
%{make_install}
%{_fixperms} %{buildroot}

%check
make test

%files
%license LICENSE COPYING
%doc Changes README README.md
%{perl_vendorlib}/*
%{_mandir}/man3/*

%changelog
* Mon Nov 23 2026 Juan Orti Alcaine <jortialc@redhat.com> - 1.19-1
- Initial package

