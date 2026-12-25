Webpage Grabber
===============

A robot that lets people read the web when they only have email. They send a command in the subject and it mails the page back. fetchmail downloads the mail, procmail matches the subject and a few scripts fetch the page.

| Subject           | Answer                                         |
|-------------------|------------------------------------------------|
| `url ADDRESS`     | The page as text                               |
| `source ADDRESS`  | The HTML source                                |
| `webpage ADDRESS` | The page and its images in a zip file          |
| `pdf ADDRESS`     | The page as a PDF                              |
| `search WORDS`    | Search results as text                         |
| `send FILE`       | A file from `fileserver/`, such as `send help` |
| `debug`           | Status, and log entries for the administrator  |


Install
-------

The scripts expect to be in `~/webpage`. On Debian or Ubuntu:

    sudo apt install fetchmail procmail msmtp-mta wget zip mime-construct unzip \
        libwww-perl liblwp-protocol-https-perl libhtml-parser-perl
    git clone https://github.com/fidian/webpage.git ~/webpage
    cd ~/webpage

1. For the `pdf` command, run `./update-chrome`. It puts Chrome's headless version in the `chrome` folder, about 280 MB, without administrator rights. If `chrome/chrome-headless-shell --version` misses libraries, installing `chromium` or Google Chrome with their dependencies fixes that. Without a browser, `pdf` answers with an error message.
2. Set up a mail program that provides `sendmail`, such as msmtp. Allow messages of at least 20 MB.
3. Copy `fetchmailrc-template` to `fetchmailrc`, run `chmod 0600 fetchmailrc` and fill in the mailbox. Gmail needs an app password.
4. Create `config` with your settings. See below.
5. Try `./url.pl -t https://example.com/`.
6. Start it from cron:

        @reboot fetchmail -f webpage/fetchmailrc > /dev/null 2>&1
        @weekly webpage/update-chrome


Configure
---------

The settings and their defaults are at the top of `procmailrc`. Anyone can request that file with `send procmailrc`, so put your changes in `config`, which stays private:

    MYEMAIL=robot@example.com
    ADMINEMAIL=me@example.com
    AUTHSERV=mx.google.com

* `AUTHSERV` is the name your mail provider writes at the start of its `Authentication-Results` header. **Setting it is recommended.** Without it, anyone can forge a sender and have the robot mail a page to that person.
* `MAXPERSENDER` and `MAXPERDAY` limit the answers in 24 hours. The defaults are 30 and 300.
* `PDFBROWSER` is the browser for `pdf`, when it should not be the one from `update-chrome` or an installed Chrome.

Two optional files hold one address or domain per line:

* `banned`: these get a message that they are banned.
* `allowed`: when this file exists, only these get an answer.


Security
--------

Every download goes through `safe-proxy`, which only connects to public addresses and limits the size and number of requests. Files larger than 15 MB are not sent.

`pdf` opens pages from strangers in a browser and runs their scripts, so keep the browser current and run the robot as its own user with no access to other files. Chrome's sandbox must work: Ubuntu 23.10 and newer only allow it for packaged browsers, so install Google Chrome there instead of using `update-chrome`.

procmail is maintained again but has a history of security problems. maildrop and Sieve (with Pigeonhole) are alternatives.

`logs/` holds the addresses and subjects of everyone who writes to the robot. Rotate or delete those files regularly.


Test
----

`tests/run` sends messages through procmail with a stub in place of `sendmail` and a web server on this machine. It sends no email. The PDF tests also need Chrome and `pdftotext` (from `poppler-utils`).


License
-------

[Mozilla Public License 2.0](LICENSE). It doesn't cover these parts, which are by other people and keep their own terms:

* The `HTML2TXT` function in `url.pl` is a changed version of `convert.pl` by Christopher Heschong.
* `fileserver/bdecod`: Boogie's Decoder, copyright 1997 ESP Team.
* `fileserver/muud`, `fileserver/netrun31` and `fileserver/netsend1`: copyright 1995 Jim Tucker.
* `fileserver/uudecode`: a newsgroup message by Patrick Beirne from 1993.
