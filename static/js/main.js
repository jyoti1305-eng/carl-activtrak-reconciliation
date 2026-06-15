console.log("MAIN JS LOADED");

document
    .getElementById("dateFilter")
    .addEventListener("change", function(){

        let value = this.value;

        let startDiv =
            document.getElementById("startDateDiv");

        let endDiv =
            document.getElementById("endDateDiv");

        if(value === "CUSTOM"){

            startDiv.style.display = "block";
            endDiv.style.display = "block";

        }
        else{

            startDiv.style.display = "none";
            endDiv.style.display = "none";

        }

    });


function setupDropZone(
    dropId,
    fileId
){

    const dropZone =
        document.getElementById(dropId);

    const fileInput =
        document.getElementById(fileId);

    dropZone.addEventListener(
        "dragover",
        function(e){

            e.preventDefault();

            dropZone.classList.add(
                "drag-over"
            );

        }
    );

    dropZone.addEventListener(
        "dragleave",
        function(){

            dropZone.classList.remove(
                "drag-over"
            );

        }
    );

   dropZone.addEventListener(
    "drop",
    function(e){

        e.preventDefault();

        fileInput.files =
            e.dataTransfer.files;

        // Trigger change event
        fileInput.dispatchEvent(
            new Event("change")
        );

        dropZone.classList.remove(
            "drag-over"
        );

    }
);

}

setupDropZone(
    "carlDrop",
    "carlFile"
);

setupDropZone(
    "activDrop",
    "activFile"
);




document
.getElementById("carlFile")
.addEventListener("change", function(){

    console.log("FILE SELECTED");

    let formData = new FormData();

    formData.append(
        "carl",
        this.files[0]
    );

    fetch("/get_employees", {
        method: "POST",
        body: formData
    })
    .then(response => response.json())
    .then(data => {

        console.log(data);

        let dropdown =
            document.getElementById(
                "employeeDropdown"
            );

        dropdown.innerHTML =
            '<option value="ALL">All Employees</option>';

        data.forEach(emp => {

            dropdown.innerHTML +=
            `<option value="${emp}">
                ${emp}
            </option>`;

        });

    })
    .catch(error => {

        console.log(error);

    });

});

document
.getElementById("reportForm")
.addEventListener(
    "submit",
    function(e){

        e.preventDefault();

        let formData =
            new FormData(this);

        fetch(
            "/generate_report",
            {
                method: "POST",
                body: formData
            }
        )
        .then(
            response => response.json()
        )
       .then(data => {

    document.getElementById("reportResult").innerHTML = `

    <div style="text-align:right; margin-bottom:10px;">
        <a href="/download/${data.report_file}"
           title="Download Excel"
           style="
                background:#e8e8e8;
                color:green;
                padding:10px 12px;
                border-radius:5px;
                text-decoration:none;
                display:inline-block;
           ">
           <i class="fa-solid fa-download"></i>
        </a>
    </div>

    <div style="overflow-x:auto;">
        ${data.preview}
    </div>

    `;

    // Destroy old DataTable if exists
    if ($.fn.DataTable.isDataTable("#previewTable")) {
        $("#previewTable").DataTable().destroy();
    }

    // Create DataTable
    $("#previewTable").DataTable({
        pageLength: 10,
        lengthMenu: [
            [10, 20, 30, 50, 100],
            [10, 20, 30, 50, 100]
        ],
        scrollX: true
    });

})
.catch(error => {
    console.error("Error:", error);
});
            }
        );
