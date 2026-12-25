import test from "node:test";
import assert from "node:assert/strict";
import {
  FORM_MESSAGES,
  validateDemoForm,
  validateEmail
} from "../js/validation.js";

test("合法输入通过校验", () => {
  const result = validateDemoForm({
    name: "陈小澄",
    email: "name@company.com",
    teamSize: "4-10"
  });
  assert.equal(result.valid, true);
  assert.deepEqual(result.errors, {});
});

test("姓名留空或只有空格时提示必填", () => {
  const result = validateDemoForm({ name: "   ", email: "name@company.com", teamSize: "1-3" });
  assert.equal(result.valid, false);
  assert.equal(result.errors.name, FORM_MESSAGES.name);
  assert.equal(result.errors.name, "请填写你的姓名。");
});

test("邮箱格式校验", () => {
  assert.equal(validateEmail("name@company.com"), true);
  assert.equal(validateEmail(" name@company.com "), true);
  assert.equal(validateEmail("chen@"), false);
  assert.equal(validateEmail("chen"), false);
  assert.equal(validateEmail("chen@a"), false);
  assert.equal(validateEmail("chen @company.com"), false);
  assert.equal(validateEmail(""), false);
});

test("邮箱非法时给出固定错误文案", () => {
  const result = validateDemoForm({ name: "陈小澄", email: "chen@", teamSize: "1-3" });
  assert.equal(result.valid, false);
  assert.equal(result.errors.email, "请输入有效的工作邮箱，例如 name@company.com。");
});

test("团队规模必须选自四个枚举值", () => {
  for (const size of ["", "3-5", "999"]) {
    const result = validateDemoForm({ name: "陈小澄", email: "name@company.com", teamSize: size });
    assert.equal(result.errors.teamSize, FORM_MESSAGES.teamSize);
  }
  for (const size of ["1-3", "4-10", "11-50", "50+"]) {
    const result = validateDemoForm({ name: "陈小澄", email: "name@company.com", teamSize: size });
    assert.equal(result.valid, true);
  }
});

test("空表单同时返回三条错误", () => {
  const result = validateDemoForm({});
  assert.equal(result.valid, false);
  assert.deepEqual(Object.keys(result.errors).sort(), ["email", "name", "teamSize"]);
});
