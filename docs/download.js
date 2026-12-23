// Marks the download that suits this device. It runs in the browser and sends nothing anywhere.
// Without it, the page shows the same options, unmarked.
(function () {
    var agent = navigator.userAgent;
    // An iPad says that it's a Mac, but a Mac has no touch screen.
    var iPad = /Macintosh/.test(agent) && navigator.maxTouchPoints > 1;
    var handheld = iPad || /Android|iPhone|iPad|iPod|Mobile|Kindle|Silk|Kobo|PocketBook/i.test(agent);
    var format = document.querySelector('.format[data-device="' + (handheld ? 'handheld' : 'computer') + '"]');
    if (!format) { return; }
    var note = document.createElement('p');
    note.className = 'suggested';
    note.textContent = 'Suggested for this device';
    format.querySelector('h2').after(note);
})();
