"use strict";

const state = {
  file: null
};

const $ = id => document.getElementById(id);

const fileInput     = $("fileInput");
const fileLabel     = $("fileLabel");
const uploadBtn     = $("uploadBtn");
const uploadBtnText = $("uploadBtnText");
const spinner       = $("spinner");
const dropZone      = $("dropZone");


function setFile(file){
  if(!file) return;
  state.file = file;
  fileLabel.textContent = file.name;
  uploadBtn.disabled = false;
}


/* -------- File Select -------- */

fileInput.addEventListener("change", (e)=>{
  const file = e.target.files[0];
  setFile(file);
});


/* -------- Drag Drop -------- */

dropZone.addEventListener("dragover", e=>{
  e.preventDefault();
  dropZone.classList.add("drag-over");
});

dropZone.addEventListener("dragleave", ()=>{
  dropZone.classList.remove("drag-over");
});

dropZone.addEventListener("drop", e=>{
  e.preventDefault();
  dropZone.classList.remove("drag-over");

  const file = e.dataTransfer.files[0];

  if(!file) return;

  if(!(file.name.endsWith(".xlsx") || file.name.endsWith(".xls"))){
    alert("Please upload an Excel file");
    return;
  }

  const dt = new DataTransfer();
  dt.items.add(file);
  fileInput.files = dt.files;

  setFile(file);
});


/* -------- Upload -------- */

uploadBtn.addEventListener("click", async ()=>{

  if(!state.file){
    alert("Please choose a file first");
    return;
  }

  uploadBtn.disabled = true;
  uploadBtnText.textContent = "Generating Excel...";
  spinner.hidden = false;

  const formData = new FormData();
  formData.append("file", state.file);

  try{

    const res = await fetch("/upload", {
      method: "POST",
      body: formData
    });

    if(!res.ok){
      throw new Error("Processing failed");
    }

    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "Structured_Inventory.xlsx";
    document.body.appendChild(a);
    a.click();
    a.remove();

    window.URL.revokeObjectURL(url);

    alert("Excel downloaded to your Downloads folder!");

  }catch(err){
    alert("Error: " + err.message);
  }

  uploadBtn.disabled = false;
  uploadBtnText.textContent = "Process Inventory";
  spinner.hidden = true;
});