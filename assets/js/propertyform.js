// Populate select options for max rooms, beds, and baths
const maxRoomsSelect = document.getElementById('max-rooms');
const bedsSelect = document.getElementById('beds');
const bathsSelect = document.getElementById('baths');

// Function to generate options for dropdown
function populateOptions(selectElement) {
    for (let i = 1; i <= 6; i++) {
        const option = document.createElement('option');
        option.value = i;
        option.text = i;
        selectElement.appendChild(option);
    }
}

// Populate options for all relevant fields
populateOptions(maxRoomsSelect);
populateOptions(bedsSelect);
populateOptions(bathsSelect);

// Media upload functionality
//const mediaUploadArea = document.getElementById('media-upload');
//const mediaInput = document.getElementById('media-input');
//
//mediaUploadArea.addEventListener('click', function () {
//    mediaInput.click();
//});
//
//mediaInput.addEventListener('change', function () {
//    const files = mediaInput.files;
//    if (files.length > 0) {
//        let fileNames = Array.from(files).map(file => file.name).join(', ');
//        mediaUploadArea.textContent = `Uploaded: ${fileNames}`;
//    } else {
//        mediaUploadArea.textContent = 'Click here to upload media (images/videos)';
//    }
//});
// Media upload functionality (generalized for multiple areas)
function handleMediaUpload(mediaUploadAreaId, mediaInputId) {
    const mediaUploadArea = document.getElementById(mediaUploadAreaId);
    const mediaInput = document.getElementById(mediaInputId);

    mediaUploadArea.addEventListener('click', function () {
        mediaInput.click(); // Trigger file input when clicking on the upload area
    });

    mediaInput.addEventListener('change', function () {
        const files = mediaInput.files;  // Get the list of selected files
        if (files.length > 0) {
            let fileNames = Array.from(files).map(file => file.name).join(', '); // Display file names
            mediaUploadArea.textContent = `Uploaded: ${fileNames}`;
        } else {
            mediaUploadArea.textContent = 'Click here to upload media (images)';
        }
    });
}

// Initialize media upload areas (for different fields)
handleMediaUpload('media-upload', 'media-input');   // For first media upload area
handleMediaUpload('media-upload1', 'media-input1'); // For second media upload area

// Handle form submission
document.getElementById('property-form').addEventListener('submit', function (event) {
    event.preventDefault();
    alert('Property form submitted!');
});
