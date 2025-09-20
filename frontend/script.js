const form = document.getElementById("uploadForm");
const output = document.getElementById("output");

form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = new FormData(form);
    output.textContent = "Deploying project...";
    try {
        const res = await fetch("http://YOUR_VPS_IP:5000/deploy", {
            method: "POST",
            body: data
        });
        const json = await res.json();
        if(json.error){
            output.textContent = "Error: " + json.error;
        } else {
            output.textContent = `✅ Project deployed!\nProject URL: ${json.url}\nProject ID: ${json.project_id}`;
        }
    } catch (err) {
        output.textContent = "Error: " + err;
    }
});
