/**
 * 预约表单校验（纯函数，零 DOM 依赖）。
 * 返回 errors 对象；无错误时 valid 为 true。
 */

export const FORM_MESSAGES = {
  name: "请填写你的姓名。",
  email: "请输入有效的工作邮箱，例如 name@company.com。",
  teamSize: "请选择团队规模。"
};

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const TEAM_SIZES = new Set(["1-3", "4-10", "11-50", "50+"]);

export function validateEmail(value) {
  return EMAIL_PATTERN.test(String(value ?? "").trim());
}

export function validateDemoForm(input) {
  const name = String(input?.name ?? "").trim();
  const email = String(input?.email ?? "").trim();
  const teamSize = String(input?.teamSize ?? "").trim();
  const errors = {};

  if (!name) {
    errors.name = FORM_MESSAGES.name;
  }
  if (!validateEmail(email)) {
    errors.email = FORM_MESSAGES.email;
  }
  if (!TEAM_SIZES.has(teamSize)) {
    errors.teamSize = FORM_MESSAGES.teamSize;
  }

  return { valid: Object.keys(errors).length === 0, errors };
}
