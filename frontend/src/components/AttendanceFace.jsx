import React, {useState} from "react";
import API from "../api/api";

export default function AttendanceFace({user}){
  const [file, setFile] = useState(null);

  const submit = async () => {
    if(!file) return alert("Choose image");
    const fd = new FormData();
    fd.append("file", file);
    const res = await API.post(`/attendance/face-checkin/${user.id}`, fd, {
      headers: {"Content-Type": "multipart/form-data"}
    });
    alert(res.data.msg);
  };

  return (
    <div>
      <p>Upload a selfie to check-in with face recognition</p>
      <input type="file" accept="image/*" onChange={e=>setFile(e.target.files[0])} />
      <button onClick={submit}>Check-in (Face)</button>
    </div>
  );
}
