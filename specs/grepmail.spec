Summary:	Search mailboxes for a particular email
Name:		grepmail
Version:	5.3503
Release:	1%{?dist}
License:	GPL-2.0-only
URL:		https://metacpan.org/release/grepmail
Source0:	https://cpan.metacpan.org/authors/id/D/DC/DCOPPIT/grepmail-%{version}.tar.gz
BuildArch:	noarch
# Module Build
BuildRequires:	coreutils
BuildRequires:	make
BuildRequires:	perl-generators
BuildRequires:	perl-interpreter
BuildRequires:	perl(:VERSION) >= 5.8.1
BuildRequires:	perl(ExtUtils::MakeMaker) >= 6.76
# Module Runtime
BuildRequires:	perl(Carp)
BuildRequires:	perl(Date::Manip)
BuildRequires:	perl(Date::Parse)
BuildRequires:	perl(Digest::MD5)
BuildRequires:	perl(Encode)
BuildRequires:	perl(File::Find)
BuildRequires:	perl(File::Glob)
BuildRequires:	perl(File::Spec)
BuildRequires:	perl(File::Temp)
BuildRequires:	perl(FileHandle)
BuildRequires:	perl(Getopt::Std)
BuildRequires:	perl(HTML::Entities)
BuildRequires:	perl(HTML::Parser) >= 3.84
BuildRequires:	perl(I18N::Langinfo)
BuildRequires:	perl(Mail::Mbox::MessageParser) >= 1.5300
BuildRequires:	perl(MIME::Base64)
BuildRequires:	perl(MIME::QuotedPrint)
BuildRequires:	perl(POSIX)
BuildRequires:	perl(strict)
BuildRequires:	perl(Text::ParseWords)
BuildRequires:	perl(Time::Local) >= 1.23
BuildRequires:	perl(Unicode::Normalize)
BuildRequires:	perl(warnings)
# Test Suite
BuildRequires:	perl(Config)
BuildRequires:	perl(Exporter)
BuildRequires:	perl(ExtUtils::Command)
BuildRequires:	perl(File::Copy)
BuildRequires:	perl(File::Path)
BuildRequires:	perl(File::Spec::Functions)
BuildRequires:	perl(lib)
BuildRequires:	perl(Test::More)
BuildRequires:	perl(vars)
# Optional Tests
BuildRequires:	perl(Archive::Tar)
# Dependencies
Requires:	perl(Date::Manip)
Requires:	perl(Date::Parse)
Requires:	perl(Digest::MD5)
Requires:	perl(Encode)
Requires:	perl(File::Find)
Requires:	perl(File::Glob)
Requires:	perl(File::Spec)
Requires:	perl(File::Temp)
Requires:	perl(HTML::Entities)
Requires:	perl(HTML::Parser) >= 3.84
Requires:	perl(I18N::Langinfo)
Requires:	perl(MIME::Base64)
Requires:	perl(MIME::QuotedPrint)
Requires:	perl(POSIX)
Requires:	perl(Text::ParseWords)
Requires:	perl(Time::Local) >= 1.23
Requires:	perl(Unicode::Normalize)

%description
Grepmail searches a normal or compressed mailbox for a given regular
expression, and returns those emails that match it. Piped input is allowed,
and date and size restrictions are supported, as are searches using logical
operators.

%prep
%setup -q -n %{name}-%{version}

%build
perl Makefile.PL INSTALLDIRS=vendor NO_PACKLIST=1 NO_PERLLOCAL=1
%{make_build}

%install
%{make_install}
%{_fixperms} -c %{buildroot}

%check
export TZ=GMT0
make test

%files
%license LICENSE
%doc Changes README.md
%{_bindir}/grepmail
%{perl_vendorlib}/Grepmail/
%{_mandir}/man1/grepmail.1*
%{_mandir}/man3/Grepmail::DateSpec.3*
%{_mandir}/man3/Grepmail::MIME.3*
%{_mandir}/man3/Grepmail::MaildirReader.3*
%{_mandir}/man3/Grepmail::TarArchive.3*

%changelog
* Fri Jan  1 2027 Paul Howarth <paul@city-fan.org> - 5.3503-1
- Update to 5.3503
  - Fixed: a month or a year after "before", "after", "since" or "between" in
    -d, like "before Jan 2004" or "since 2004", took its missing day and month
    from another part of the date or from today, or was rejected ("before Feb
    2004" on the 31st); it now stands for the start of the month or year (GH#51)
  - Corrected the documentation of -d: "after" and "since" include the day
    given, instead of starting on the following day

* Tue Dec 15 2026 Paul Howarth <paul@city-fan.org> - 5.3502-1
- Update to 5.3502
  - Faster on mailboxes of small emails: text that isn't UTF-8 is read as
    Windows-1252 without loading Encode, which took longer than searching a
    10 MB mailbox of small emails, and HTML::Parser and the -d date parsing are
    loaded only when they are needed
  - Faster on mailboxes with large attachments: email bodies are no longer
    copied while they are checked for text to decode, and the check for 8-bit
    text looks at many bytes at a time and skips multipart bodies whose parts'
    headers already show what to decode
  - Faster on emails with attachments: the parts of a multipart email are
    decoded in one pass, looking at each part's header once instead of three
    times, and without splitting the whole body into pieces
  - The Maildir code is loaded only when a directory is searched, and the tar
    archive code only when a named file is, which saves about 1 ms per run
  - Replace the Free Software Foundation's old postal address in LICENSE with
    its web addresses, as in the FSF's current license text

* Mon Dec 14 2026 Paul Howarth <paul@city-fan.org> - 5.3501-1
- Update to 5.3501
  - Fixed: HTML parts were searched with their paragraphs and other blocks run
    together ("alpha" and "beta" in two paragraphs matched "alphabeta"),
    because the list of block tags was set after the main code had run
  - Fixed: A character whose bytes were split across two encoded words in a
    header, as some mail programs do, was decoded into garbage
  - Fixed: A part whose Content-Type can't be parsed is searched as text/plain,
    as RFC 2045 says, instead of being left encoded
  - Fixed: Text in UTF-7 or HZ, which has no 8-bit bytes, was never decoded,
    and HZ-GB-2312 was decoded as GB2312
  - Text labeled GB2312 is decoded as GBK, its superset, as browsers do, since
    such mail often has GBK characters
  - The decoding is now done by a module, Grepmail::MIME, with methods named
    like Email::MIME's (header_str, body, body_str, subparts, walk_parts,
    filename), plus searchable_header and searchable_body for what grepmail
    searches; it is as fast as the code it replaces, about 3 times faster than
    doing the same with Email::MIME, and it keeps parts that have no header,
    decodes 8-bit headers and never dies on a badly formed email
  - The main program is now a subroutine called at the end of the script, so
    file-level variables set below it are set before it runs (them being
    unset caused the HTML paragraph bug fixed above)
  - -D prints the versions of the modules grepmail actually loaded, at the
    start and, for modules loaded later like Date::Manip or Digest::MD5, at
    the end, instead of a fixed list that had to be kept up to date
  - The Maildir reader, the tar archive reader and the -d date parsing are
    now modules, Grepmail::MaildirReader, Grepmail::TarArchive and
    Grepmail::DateSpec, with unit tests, including tests that archive entries
    can't be written outside the extraction directory
  - Move the TODO items to GitHub issues and remove the TODO file
  - Restyle the code: 120-column lines, separator comments, one module per
    "use" line, early returns, snake_case variable names, quoted hash keys,
    documented settings, and comments without history
  - Fixed: a "$" in a pattern was handled wrongly. An escaped "\$" or a "$" in
    a character class, as in '\$[0-9]' or '[$]5', matched a line break
    instead of a dollar sign. In mailboxes with "\r\n" line endings, only
    the first "$" matched at the end of a line, so '(foo$|bar$)' couldn't
    find "bar". With -Y, a "$" never matched.
  - Fixed: "--help" or "--version" as the value of an option, as in
    "grepmail -e --help", printed the help or the version instead of searching
    for it
  - Fixed: -j with a character that is special in a regular expression, like
    "*", made grepmail die with a regex error
  - Fixed: With Date::Parse 2.31 or later, a -d date without a year, like
    "dec 25" or "jan 15 10:00", was put in the wrong year (2011 instead of
    2026, for example); Date::Parse now returns the century as well, which
    shifted the parts of the date that grepmail filled in
  - Fixed: -M searched binary attachments when the email's boundary wasn't
    quoted and was followed by another parameter or a space, as in
    "boundary=XyZ; charset=us-ascii"; it also missed a match at the first
    character of a binary attachment
  - -D quotes the arguments with spaces in the command line it prints, as it
    was meant to, and says "[No date line found]" instead of "[No subject
    line found]" for an email without a date
  - Merge the matching code for patterns and -E expressions, which repeated
    the code that prints or counts a match six times
  - Load File::Find, Digest::MD5 and Date::Parse without checking that they
    are installed; they are core modules or prerequisites, so the checks and
    the fallback for a missing Digest::MD5 never ran
  - The tests share one function that runs a grepmail command and compares
    its output with the expected results, instead of 32 copies of it
  - The documentation has an ALTERNATIVES section comparing grepmail with
    mu, notmuch, mairix, mblaze, mboxgrep and ripgrep

* Thu Dec 10 2026 Paul Howarth <paul@city-fan.org> - 5.3500-1
- Update to 5.3500
  - grepmail now searches what people read: with 5.3400 and this release, all
    the planned "search what people read" changes are done (transfer encodings,
    character sets, HTML, Unicode normalization and RFC 2231 names); compared
    with 5.3300, make testspeed on 10 MB mailboxes takes 12%% to 48%% longer
    when parsing with Perl (70 to 93 ms for a mailbox with large attachments,
    115 to 171 ms for one of small emails, 231 to 258 ms compressed) and 57%%
    to 79%% longer when reading from the cache (most of the extra time is spent
    decoding base64 and quoted-printable text parts)
  - CHANGE IN DEFAULT BEHAVIOR: search the text people read
    - This fixes a long-standing bug, since grepmail should always have
      searched decoded text: the encoded words of the header and the base64 and
      quoted-printable encodings of the text parts are decoded before searching
    - A word split by a quoted-printable soft line break is now found, and so
      is text in a base64 body
    - Emails are still printed as they are stored
    - The new -U flag searches emails as they are stored, for the encoded text
      itself
  - CHANGE IN DEFAULT BEHAVIOR: decoded text is converted from its character
    set, so a pattern with non-ASCII characters matches whatever character set
    an email uses: "café" finds ISO-8859-1, UTF-8 and Windows-1252 emails alike,
    and -i works for non-ASCII letters
    - Text in encoded words, in text parts and in 8-bit headers is converted
    - Text without a character set is read as UTF-8 if it is valid UTF-8, and
      otherwise as Windows-1252
    - Patterns are read as UTF-8, or else in the locale's character set
    - -U still searches the bytes as they are stored
  - CHANGE IN DEFAULT BEHAVIOR: HTML parts are searched as the text a browser
    shows, without tags, comments, scripts and styles, and with entities
    decoded and white space collapsed
    - "R&D" now finds "R&amp;D", and a phrase broken up by tags or line breaks
      is found
    - grepmail now requires HTML::Parser
  - CHANGE IN DEFAULT BEHAVIOR: the decoded text and the pattern are put into
    Unicode normalization form C, so an accented letter matches whether it is
    written as one character or as a letter and a combining accent
  - Search Maildir folders: a directory with "cur" and "new" subdirectories is
    searched as one mailbox, with or without -R
    - Messages are searched in delivery order, and printed as an mbox, with a
      "From " line, ">From " quoting, and Status: and X-Status: headers from the
      Maildir flags
    - With -R, Maildir++ subfolders are searched too, and the files inside a
      Maildir are no longer reported as "not a mailbox"
  - New -o flag: print the matching emails of each mailbox in the order of
    their Date: headers
    - Matches are kept in a temporary file until the mailbox is done, so it
      works for mbox files, Maildirs, compressed files and standard input
      without holding the emails in memory
  - Search tar archives (also compressed) of mbox files and Maildirs
    - Each is extracted into a temporary directory, which is deleted afterwards,
      also on errors and Ctrl-C
    - Entries that would land outside it are skipped, and names the local file
      system can't hold are changed
  - -i, -w, -S and -M can be used with -E; -i and -w apply to each /.../ in the
    expression, and -S and -M hide the signature and non-text attachments from
    it
  - -Y with -b is an error, since -Y searches headers; -Y with -v, which
    already worked, is now tested
  - Fix the error for -e with -f, which said "-e can not be used with -E"
  - Fix a crash on Ctrl-C when the signal was ignored before grepmail started,
    as in a background job of a non-interactive shell
  - -j also looks at the X-Status: header, where mbox readers keep the
    answered (A), flagged (F) and deleted (D) flags
  - Rewrite anonymize_mailbox, for attaching a mailbox to a bug report; it now
    anonymizes every header field except the ones grepmail searches by (Date,
    Status and the like), keeps the dates of "From " lines and Received:
    fields, replaces message IDs consistently so -u still works, and keeps MIME
    attachments intact: boundaries and part headers stay, base64 and
    quoted-printable stay validly encoded, and each part is anonymized by its
    own type (it reads compressed mailboxes and standard input too)
  - -D prints the versions of Perl and the modules grepmail uses, the
    compression programs it found and their versions, and the cache and
    temporary directories; -D -V prints them along with the version
  - -E expressions are compiled once instead of for every email, which makes -E
    about twice as fast, as fast as a plain search
    - An expression that doesn't compile is now reported, instead of matching
      nothing
    - $H, $B and $E are short for $email_header, $email_body and $email, and the
      new -A flag loads modules for the expression, like perl's -M
  - New -N flag: print only the newest N matching emails of all the mailboxes
    searched, in date order
  - Flags in the GREPMAIL_OPTIONS environment variable are used before the ones
    on the command line
  - Attachment names in RFC 2231 form (filename*=UTF-8''...) and encoded words
    in the headers of MIME parts are decoded before searching
  - -u compares emails without a Message-ID by their From, Date, Subject, To
    and Cc fields instead of the whole header, so copies that differ in fields
    like X-Mozilla-Status count as duplicates

* Tue Dec  8 2026 Paul Howarth <paul@city-fan.org> - 5.3300-1
- Update to 5.3300
  - Keep the cache in a directory, with a file for each mailbox:
    $XDG_CACHE_HOME/grepmail, or ~/.cache/grepmail
    - -C now names the directory
    - The cache file of earlier versions, ~/.grepmail-cache, is deleted the
      first time this version runs
  - Require Mail::Mbox::MessageParser 1.5300, which keeps its cache in a
    directory
  - Warn when the cache can't be set up, instead of silently running without it
    (-q turns the warning off)
  - "make testspeed" gives each grepmail its own cache directory with -C; it
    used to edit a cache file name into each copy of grepmail, which no longer
    matched the code, so both shared ~/.grepmail-cache, and the "Cache Init"
    runs didn't start from an empty cache

* Tue Dec  8 2026 Paul Howarth <paul@city-fan.org> - 5.3201-1
- Update to 5.3201
  - Fix minimum perl version
  - Switch the build from Module::Install to plain ExtUtils::MakeMaker; the
    build no longer asks where to install - use INSTALL_BASE or local::lib
  - Date::Manip and Digest::MD5 are listed as recommended modules.
  - Install the grepmail man page again (CPAN RT#127824)
  - Report bugs on GitHub Issues instead of RT
  - Move the POD and Perl::Critic checks to author tests in xt/author, and drop
    the compile test, so users no longer need Test::Compile
  - Add GitHub Actions CI for Linux (perl 5.8 to latest), macOS and Windows
  - Require perl 5.8.1, the oldest version modern CPAN tools support, and drop
    the workarounds for perl 5.6 warning bugs
  - Use a plain version string, which every toolchain can parse
  - The tests no longer need File::Slurper
  - Rename CHANGES to Changes in the standard format, with an author test to
    keep it that way
  - Release from CI: pushing a version tag tests, builds and, after approval,
    uploads to CPAN
  - Convert the README to Markdown (README.md) and refresh it
  - With -R, find mailboxes and directories given by name in the mail
    directories (MAILDIR, ~/mail and so on), as grepmail does without -R,
    and report names it can't find instead of ignoring them (CPAN RT#151209)
  - The tests no longer fail because of warnings from the modules grepmail
    uses, such as Date::Manip's on perl 5.41.4 and later; Date::Manip 6.97,
    which fixed them, is now the recommended version (CPAN RT#155901)
  - Fix patterns ending in $ when searching several mailboxes with different
    line endings (Unix and DOS); the pattern was compiled once, for the first
    mailbox's line ending, so it missed matches in the others
  - "make testspeed MMMP_OLD=<lib dir> MMMP_NEW=<lib dir>" compares grepmail
    using two versions of Mail::Mbox::MessageParser, instead of comparing
    grepmail with grepmail.old
  - Add a speed test on a mailbox of small emails, where the time spent per
    email shows
  - "make testspeed" alternates the old and new trials, so that changes in
    the machine's speed during the run affect both alike
  - Fix date spans: "-d 2000" and "-d 'Feb 2000'" missed the last day of leap
    years and Feb 29, a day with a daylight saving change was an hour off, and
    an email dated exactly at the start of a span didn't match it
  - Dates can be Unix times, as in "-d @1281722966" (SourceForge patch 3044531)
  - Don't show Date::Manip's "DM5 is deprecated" warning, which it gives on
    perl 5.8 where its old code is the only kind it can use
  - "make testspeed" takes minutes instead of about an hour: it uses
    Benchmark::Timer 0.73's CPU time, trimmed mean and batches of runs, and
    stops at 2%% error with 95%% confidence
  - Expand wildcards in a mailbox name that the shell passed through unchanged
    because nothing in the current directory matched, so
    "grepmail pattern 2022/*" searches the mailboxes in 2022 in your mail
    directory (CPAN RT#151209)
- Use %%{make_build} and %%{make_install}

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-25
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-24
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Thu Jul 24 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-23
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Fri Jan 17 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-22
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Jul 18 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-21
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-20
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sat Jan 20 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-19
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Thu Jul 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-18
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Fri Jul 14 2023 Paul Howarth <paul@city-fan.org> - 5.3111-17
- Avoid use of deprecated patch syntax
- Use %%license unconditionally

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-16
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-15
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Tue May 31 2022 Jitka Plesnikova <jplesnik@redhat.com> - 5.3111-14
- Perl 5.36 rebuild

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-12
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri May 21 2021 Jitka Plesnikova <jplesnik@redhat.com> - 5.3111-11
- Perl 5.34 rebuild

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Tue Jun 23 2020 Jitka Plesnikova <jplesnik@redhat.com> - 5.3111-8
- Perl 5.32 rebuild

* Wed Jan 29 2020 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Thu Jul 25 2019 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Sun Jun 23 2019 Paul Howarth <paul@city-fan.org> - 5.3111-5
- Workaround for FTBFS with Test::Compile ≥ 2.0.0

* Fri May 31 2019 Jitka Plesnikova <jplesnik@redhat.com> - 5.3111-4
- Perl 5.30 rebuild

* Fri Feb 01 2019 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Fri Jul 13 2018 Fedora Release Engineering <releng@fedoraproject.org> - 5.3111-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Thu Jul 12 2018 Paul Howarth <paul@city-fan.org> - 5.3111-1
- Update to 5.3111
  - Fix test case for binary data
  - Updating META.yml
  - Fix Makefile.PL warning
  - Fix deleting of inc during release process
  - Better fix for AutomatedTester warning

* Mon Jul  9 2018 Paul Howarth <paul@city-fan.org> - 5.3109-1
- Update to 5.3109
  - Switch from File::Slurp to File::Slurper

* Sun Jul  8 2018 Paul Howarth <paul@city-fan.org> - 5.3108-1
- Update to 5.3108
  - Check in standard tests, including one that skips the compile check on
    Windows
  - Attempt to be more compatible with CPAN testing, which apparently doesn't
    support symlinks
  - Disable "check redirect to input file" feature on Windows, where apparently
    it doesn't work

* Wed Jul 04 2018 Petr Pisar <ppisar@redhat.com> - 5.3105-2
- Perl 5.28 rebuild

* Tue Jul  3 2018 Paul Howarth <paul@city-fan.org> - 5.3105-1
- Update to 5.3105
  - Add standard tests
  - Search headers of attachments, such as filename
  - Detect when someone accidentally makes STDOUT or STDERR also an input file
  - Fix compatibility issue with newer versions of perl, which remove "." from
    @INC
- Simplify find command using -delete
- Drop buildroot cleaning in %%install section
- Drop legacy Group: tag

* Thu Jun 28 2018 Jitka Plesnikova <jplesnik@redhat.com> - 5.3104-11
- Perl 5.28 rebuild

* Wed Feb 07 2018 Fedora Release Engineering <releng@fedoraproject.org> - 5.3104-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_28_Mass_Rebuild

* Wed Jul 26 2017 Fedora Release Engineering <releng@fedoraproject.org> - 5.3104-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Mass_Rebuild

* Mon Jun 05 2017 Jitka Plesnikova <jplesnik@redhat.com> - 5.3104-8
- Perl 5.26 rebuild

* Wed May 17 2017 Jitka Plesnikova <jplesnik@redhat.com> - 5.3104-7
- Fix building on Perl without '.' in @INC

* Fri Feb 10 2017 Fedora Release Engineering <releng@fedoraproject.org> - 5.3104-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_26_Mass_Rebuild

* Sun May 15 2016 Jitka Plesnikova <jplesnik@redhat.com> - 5.3104-5
- Perl 5.24 rebuild

* Wed Feb 03 2016 Fedora Release Engineering <releng@fedoraproject.org> - 5.3104-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_24_Mass_Rebuild

* Wed Jun 17 2015 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 5.3104-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_23_Mass_Rebuild

* Sat Jun 06 2015 Jitka Plesnikova <jplesnik@redhat.com> - 5.3104-2
- Perl 5.22 rebuild

* Sun May  3 2015 Paul Howarth <paul@city-fan.org> - 5.3104-1
- Update to 5.3104
  - Clarify licensing terms
  - Don't install private Module::Install extension (CPAN RT#103482)
  - Move verbose testing to a private module, and implement it in a way that
    doesn't require editing the Makefile after it is generated
  - Require File::Slurp instead of including it, to avoid potential problems
    like this:
    http://www.cpantesters.org/cpan/report/86a0145a-e52b-11e4-a1d1-8536eb4f9f07
  - Miscellaneous fixes for Windows compatibility, including weaking the
    invalid mailbox test so that it only looks for output from grepmail, and
    not any "broken pipe" message from the OS

* Mon Apr 13 2015 Paul Howarth <paul@city-fan.org> - 5.3102-1
- Update to 5.3102
  - Force the user to upgrade their Time::Local, to work around bugs in the
    stock version that came with old OSes like RHEL 5
    http://www.cpantesters.org/cpan/report/61043eda-dd0e-11e4-abc4-b553e14af301
  - Enable verbose testing for CPAN-testers
  - Consolidate issue tracking at rt.cpan.org
  - Use proper temp dir instead of t/temp
- License changed to GPLv2

* Sun Apr  5 2015 Paul Howarth <paul@city-fan.org> - 5.3101-1
- Update to 5.3101
  - Add explicit include for Module::AutoInstall
    (https://code.google.com/p/grepmail/issues/detail?id=1)
  - Improve the recursive.t test
    (https://code.google.com/p/grepmail/issues/detail?id=2)
  - Add explicit "provides" to META.yml

* Wed Mar 25 2015 Paul Howarth <paul@city-fan.org> - 5.3100-1
- Update to 5.3100
  - Move code to github
  - Fixed a bug where complex -E search patterns containing '\/' would fail to
    match emails properly (http://bugs.debian.org/432083)
  - Add POD test
  - Update tests to use Config{perlpath} for better compatibility with
    automated testing
  - Prevent MakeMaker from recursing into any "old" directory
  - Fix t/invalid_date.t to work even when Date::Manip is not installed
  - Fix t/nonexistent_mailbox.t - broken STDIN does not cause $SIG{PIPE}
  - Added lzip support (http://sourceforge.net/p/grepmail/patches/8/)
  - Added xz support
  - Fix incompatibility with newer versions of Date::Manip (CPAN RT#54621)
- Classify buildreqs by usage
- Drop %%defattr, redundant since rpm 4.4
- Use %%license where possible
- Use DESTDIR rather than PERL_INSTALL_ROOT
- Use %%{_fixperms} macro rather than our own chmod incantation
- Don't need to run test suite with LANG=C
- Don't need to remove empty directories from the buildroot

* Thu Aug 28 2014 Jitka Plesnikova <jplesnik@redhat.com> - 5.3034-15
- Perl 5.20 rebuild

* Sat Jun 07 2014 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 5.3034-14
- Rebuilt for https://fedoraproject.org/wiki/Fedora_21_Mass_Rebuild

* Sat Aug 03 2013 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 5.3034-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_20_Mass_Rebuild

* Fri Aug 02 2013 Petr Pisar <ppisar@redhat.com> - 5.3034-12
- Perl 5.18 rebuild

* Thu Feb 14 2013 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 5.3034-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_19_Mass_Rebuild

* Thu Jul 19 2012 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 5.3034-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_18_Mass_Rebuild

* Fri Jun 22 2012 Petr Pisar <ppisar@redhat.com> - 5.3034-9
- Perl 5.16 rebuild

* Sat Jan  7 2012 Paul Howarth <paul@city-fan.org> 5.3034-8
- Fedora 17 Mass Rebuild

* Sat Oct  8 2011 Paul Howarth <paul@city-fan.org> 5.3034-7
- BR/R: perl(Digest::MD5) for improved memory usage
- BR: perl(Carp)
- Nobody else likes macros for commands

* Tue Jul 19 2011 Petr Sabata <contyk@redhat.com> 5.3034-6
- Perl mass rebuild

* Wed Feb 09 2011 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> 5.3034-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_15_Mass_Rebuild

* Tue Jun 01 2010 Marcela Maslanova <mmaslano@redhat.com> 5.3034-4
- Mass rebuild with perl-5.12.0

* Mon Feb 15 2010 Paul Howarth <paul@city-fan.org> 5.3034-3
- Fix incompatibilities with Date::Manip 6.x (#564839, CPAN RT#54621)

* Fri Dec  4 2009 Stepan Kasal <skasal@redhat.com> 5.3034-2
- Rebuild against perl 5.10.1

* Wed Sep  2 2009 Paul Howarth <paul@city-fan.org> 5.3034-1
- Update to 5.3034
  - fix man page year typo (Debian bug #428973)
  - updated to the latest version of Module::Install
  - added TODO to the distribution
  - fix a bug where grepmail could abort with -L
  - fix a bug in the -R test that could cause a false test failure
  - fix uninitialized variable warnings for emails missing certain headers
- URLs moved back to search.cpan.org
- Buildreq perl(Test::More)
- Buildreq perl(Module::AutoInstall), should have been bundled
- Revert change to t/recursive.t from 5.3033 that causes test failure
- Patch t/nonexistent_mailbox.t to support changed behaviour of
  Mail::Mbox::MessageParser >= 1.5002

* Fri Jul 24 2009 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> 5.3033-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_12_Mass_Rebuild

* Tue Feb 24 2009 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> 5.3033-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_11_Mass_Rebuild

* Thu Feb  7 2008 Tom "spot" Callaway <tcallawa@redhat.com> 5.3033-4
- Rebuild for new perl

* Wed Apr 18 2007 Paul Howarth <paul@city-fan.org> 5.3033-3
- Buildrequire perl(ExtUtils::MakeMaker) instead of perl-devel

* Thu Mar  8 2007 Paul Howarth <paul@city-fan.org> 5.3033-2
- Buildrequire perl-devel for Fedora 7 onwards

* Fri Mar  2 2007 Paul Howarth <paul@city-fan.org> 5.3033-1
- Update to 5.3033
- CPAN RT#24341 fixed upstream, remove patch
- Permissions fixes in %%prep no longer needed
- Changed download host from dl.sf.net to downloads.sf.net

* Tue Feb 27 2007 Paul Howarth <paul@city-fan.org> 5.3032-5
- Add patch to fix CPAN RT#24341 (test suite failures with recent
  Mail::Mbox::MessageParser)
- Fix argument order for find with -depth

* Tue Aug 29 2006 Paul Howarth <paul@city-fan.org> 5.3032-4
- FE6 rebuild

* Thu Feb 16 2006 Paul Howarth <paul@city-fan.org> 5.3032-3
- Don't use macros in command paths, hardcode them instead

* Wed Oct 12 2005 Paul Howarth <paul@city-fan.org> 5.3032-2
- Remove spec file comments about package naming (#170506)

* Wed Oct 12 2005 Paul Howarth <paul@city-fan.org> 5.3032-1
- Fedora Extras submission
