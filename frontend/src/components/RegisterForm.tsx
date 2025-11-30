import { useState, type ChangeEvent, type FormEvent } from "react";
import axios, { isAxiosError } from "axios";
import { Loader2 } from "lucide-react";

/**
 * 🍽️ RegisterForm — Food‑Recommender Chatbot 회원가입
 * Tailwind 기반 미니멀 카드 UI
 */

type Gender = "male" | "female";
type Activity = "low" | "medium" | "high";

interface FormState {
  name: string;
  age: number;
  gender: Gender;
  height_cm: number;
  weight_kg: number;
  activity_level: Activity;
}

const initialState: FormState = {
  name: "",
  age: 0,
  gender: "male",
  height_cm: 170,
  weight_kg: 70,
  activity_level: "low",
};

const baseInput =
  "border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-emerald-500";

export default function RegisterForm() {
  const [form, setForm] = useState<FormState>(initialState);
  const [msg, setMsg] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  /* ───────── input handler ───────── */
  const handleChange = <K extends keyof FormState>(
    e: ChangeEvent<HTMLInputElement | HTMLSelectElement>
  ) => {
    const { name, value } = e.target;
    const key = name as K;
    const numeric = ["age", "height_cm", "weight_kg"]; // 숫자 필드 식별
    setForm((prev) => ({
      ...prev,
      [key]: numeric.includes(key as string) ? Number(value) : (value as any),
    }));
  };

  /* ───────── submit ───────── */
  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setMsg(null);
    try {
      const res = await axios.post("/api/users/register", form);
      setMsg(`✔️ 가입 완료! 👤 ID: ${res.data.id}`);
      setForm(initialState);
    } catch (err: unknown) {
      if (isAxiosError(err)) {
        setMsg(err.response?.data?.detail ?? "❌ 서버 오류");
      } else {
        setMsg("❌ 알 수 없는 오류");
      }
    } finally {
      setLoading(false);
    }
  };

  /* ───────── JSX ───────── */
  return (
    <div className="max-w-md w-full px-6 py-8 bg-white/80 backdrop-blur rounded-2xl shadow-xl">
      <h1 className="text-2xl font-bold mb-6 text-center">
        🍱 fChatbot 회원가입
      </h1>

      <form onSubmit={onSubmit} className="flex flex-col gap-4">
        {/* 이름 */}
        <input
          name="name"
          placeholder="이름"
          value={form.name}
          onChange={handleChange}
          className={baseInput}
          required
        />

        {/* 나이 / 성별 */}
        <div className="grid grid-cols-2 gap-4">
          <input
            name="age"
            type="number"
            placeholder="나이"
            value={form.age}
            onChange={handleChange}
            className={baseInput}
            min={1}
          />
          <select
            name="gender"
            value={form.gender}
            onChange={handleChange}
            className={baseInput}
          >
            <option value="male">남성</option>
            <option value="female">여성</option>
          </select>
        </div>

        {/* 키 / 몸무게 */}
        <div className="grid grid-cols-2 gap-4">
          <input
            name="height_cm"
            type="number"
            placeholder="키(cm)"
            value={form.height_cm}
            onChange={handleChange}
            className={baseInput}
          />
          <input
            name="weight_kg"
            type="number"
            placeholder="몸무게(kg)"
            value={form.weight_kg}
            onChange={handleChange}
            className={baseInput}
          />
        </div>

        {/* 활동 수준 */}
        <select
          name="activity_level"
          value={form.activity_level}
          onChange={handleChange}
          className={baseInput}
        >
          <option value="low">활동 적음</option>
          <option value="medium">보통</option>
          <option value="high">활동 많음</option>
        </select>

        <button
          disabled={loading}
          className="bg-emerald-600 hover:bg-emerald-700 text-white font-medium py-2 rounded-lg flex items-center justify-center disabled:opacity-60"
        >
          {loading ? <Loader2 className="animate-spin" size={18} /> : "회원가입"}
        </button>
      </form>

      {msg && (
        <p className="mt-4 text-center text-sm font-medium text-emerald-700">
          {msg}
        </p>
      )}
    </div>
  );
}
