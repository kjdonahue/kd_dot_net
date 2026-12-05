function setOverlayPhotoSrc(id) {
    const tile = document.getElementById(id);
    const photo = new Image();
    photo.id = 'enlargedPhoto';
    photo.alt = tile.alt;
    photo.sizes = '60vw';
    photo.srcset = tile.srcset;
    photo.src = tile.src;
    document.querySelector('.photoContainer').replaceChildren(photo);
    $('#overlay-photo').stop(true).fadeIn(400);
}

// function to reset the selected overlay photo and its info to empty.
// Without this, we would get a flash of an empty img tag on fadeOut of the selectedPhoto.
function clearVals() {
    state.selectedPhotoIndex = null;
    document.querySelector('.photoContainer').replaceChildren();
}

function minimizePhoto() {
    $('body').find($('#overlay-photo')).fadeOut(200, clearVals)
}

function navigateLeft() {
    // if user clicks left arrow from first item in list, navigate to last photo
    var index = state.selectedPhotoIndex - 1 === -1 ? state.photoIds.length - 1 : state.selectedPhotoIndex - 1;
    state.selectedPhotoIndex = index;
    setOverlayPhotoSrc(state.photoIds[index]);
}

function navigateRight() {
    // if user clicks left arrow from first item in list, navigate to last photo
    var index = state.selectedPhotoIndex + 1 === state.photoIds.length ? 0 : state.selectedPhotoIndex + 1;
    state.selectedPhotoIndex = index;
    setOverlayPhotoSrc(state.photoIds[index]);
}

function enlargePhoto(event) {
    // only enlarge photo if the screen is wider than 800 px. otherwise the images fill width anyway
    if (window.innerWidth >= 800) {
        var id;
        var target = $(event.target);

        if (target.is('img')) {
            id = target.attr('id');
        }

        state.selectedPhotoIndex = state.photoIds.findIndex(elem => elem === Number(id));

        setOverlayPhotoSrc(id);
        //setOverlayPhotoSrc('./styles/pics/kyle3.jpg');
    }
}

// handle keypress events if enlarged photo is showing
$(document).keyup(function(e) {
    if (document.getElementById('overlay-photo').style.display === 'block') {
        switch(e.keyCode) {
            // ESC
            case 27:
                minimizePhoto();
                break;
            // Left arrow
            case 37:
                navigateLeft();
                break;
            // Right arrow
            case 39:
                navigateRight();
                break;
        }
    }
});
