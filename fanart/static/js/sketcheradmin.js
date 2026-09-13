function nop() {}

// Mirrors the pre-2017 Sketcher/sketcheradmin.js's own structure and
// polling cadence - see sketcher/templates/sketcher/admin.html for
// sketcherAdminUrls (populated server-side via {% url %}, since a plain
// static file can't resolve Django URL names itself).

function refreshUserList() {
    $('#userlist').load(sketcherAdminUrls.users);
}

// Within this many pixels of the bottom still counts as "at the bottom" -
// mirrors AUTOSCROLL_THRESHOLD_PX in sketcher-web's ChatPanel.tsx.
var LOG_AUTOSCROLL_THRESHOLD_PX = 4;

function refreshLog() {
    var container = document.getElementById('logportletcontainer');
    // Sticky autoscroll, same rule as sketcher-web's chat pane: only
    // follow new lines to the bottom if the user was already there right
    // before this refresh: read it now, since #logportlet's own content
    // (and thus scrollHeight) is about to change once .load() resolves.
    var wasAtBottom = container.scrollHeight - container.scrollTop - container.clientHeight <= LOG_AUTOSCROLL_THRESHOLD_PX;
    $('#logportlet').load(sketcherAdminUrls.log, function() {
        if (wasAtBottom) {
            container.scrollTop = container.scrollHeight;
        }
    });
}

function refreshResetStatus() {
    $('#resetstatus').load(sketcherAdminUrls.resetStatus);
}

function refreshBanned() {
    $('#bannedartists').load(sketcherAdminUrls.banned);
}

function sketcherAdminFnc(fnc, user) {
    if (fnc === 'kick') {
        $.post(sketcherAdminUrls.kick, { username: user }, function(data) {
            $('#actionresult').html(data);
        });
    }
}

function sketcherAdminBroadcast() {
    var text = $('#broadcasttext').val();
    $.post(sketcherAdminUrls.broadcast, { text: text }, function(data) {
        $('#actionresult').html(data);
        $('#broadcasttext').val('');
    });
}

function sketcherAdminResetCanvas() {
    if (!confirm('This will disconnect every connected user and restart the Sketcher server in 5 minutes. Continue?')) {
        return;
    }
    sketcherAdminSendReset('schedule');
}

function sketcherAdminCancelReset() {
    sketcherAdminSendReset('cancel');
}

function sketcherAdminSendReset(action) {
    // $.post's third-argument callback only fires on HTTP success - a
    // permission failure on the server (see SketcherAdminResetView)
    // returns a 500, which would otherwise fail completely silently here
    // instead of surfacing anywhere, same as it did on the Java side
    // before that bug was found. .fail() reports it into #actionresult
    // like every other action on this page does.
    $.post(sketcherAdminUrls.reset, { action: action })
        .done(function(data) {
            $('#actionresult').html(data);
            refreshResetStatus();
        })
        .fail(function(xhr) {
            $('#actionresult').html(xhr.responseText || 'Could not update the reset.');
        });
}

function sketcherAdminBan() {
    var username = $('#banusername').val();
    var reason = $('#banreason').val();
    $.post(sketcherAdminUrls.ban, { username: username, reason: reason }, function(data) {
        $('#actionresult').html(data);
        refreshBanned();
    });
}

function sketcherAdminUnban(banId) {
    $.post(sketcherAdminUrls.unban, { ban_id: banId }, function() {
        refreshBanned();
    });
}

$(document).ready(function() {
    // The initial log content is server-rendered directly into #logportlet
    // (see admin.html's own {% include %}), not fetched via refreshLog, so
    // sticky autoscroll's "only scroll if already at the bottom" check
    // never runs for it - without this, the very first paint would just
    // sit wherever the server-rendered content happens to overflow to
    // (i.e. the top), and stay there until the user manually scrolled
    // down once.
    var initialLogContainer = document.getElementById('logportletcontainer');
    if (initialLogContainer) {
        initialLogContainer.scrollTop = initialLogContainer.scrollHeight;
    }

    setInterval(refreshLog, 5000);
    setInterval(refreshUserList, 5000);
    setInterval(refreshResetStatus, 15000);

    $('#broadcasttext').keyup(function(e) {
        if (e.keyCode === 13) {
            sketcherAdminBroadcast();
        }
    });
});
