import React, {useState} from "react";
import API from "../api/api";

export default function PayslipList({employees}){
  const [month, setMonth] = useState("");

  const gen = async (userId) => {
    if(!month) return alert("Pick month like 2025-12");
    const res = await API.post("/payroll/generate", {user_id: userId, month});
    alert("Generated");
  };

  const download = async (payrollId) => {
    const url = API.defaults.baseURL + `/payroll/download/${payrollId}`;
    window.open(url, "_blank");
  };

  return (
    <div>
      <input placeholder="YYYY-MM (e.g. 2025-12)" value={month} onChange={e=>setMonth(e.target.value)} />
      <ul>
        {employees.map(e=>(
          <li key={e.id}>
            {e.name} {e.email}
            <button onClick={()=>gen(e.id)}>Generate</button>
          </li>
        ))}
      </ul>
    </div>
  );
}
