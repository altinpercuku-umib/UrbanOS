
import { useState } from "react";

const initialValues = {
  name: "",
  registration_number: "",
  tax_number: "",
  industry: "",
  description: "",
  country: "",
  city: "",
  street_address: "",
  postal_code: "",
  email: "",
  phone_number: "",
  website: "",
  status: "PROSPECT",
};

export default function BusinessForm({
  business,
  onSubmit,
  onCancel,
  saving,
}) {
  const [formData, setFormData] = useState({
    ...initialValues,
    ...(business || {}),
  });

  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    onSubmit(formData);
  };

  const fields = [
    { name: "name", label: "Business name", required: true },
    { name: "registration_number", label: "Registration number" },
    { name: "tax_number", label: "Tax number" },
    { name: "industry", label: "Industry" },
    { name: "email", label: "Email", type: "email" },
    { name: "phone_number", label: "Phone number" },
    { name: "website", label: "Website" },
    { name: "country", label: "Country" },
    { name: "city", label: "City" },
    { name: "street_address", label: "Street address" },
    { name: "postal_code", label: "Postal code" },
  ];

  const inputClass =
    "w-full border border-[#dededb] bg-white px-3 py-2.5 text-sm outline-none focus:border-[#263b59]";

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {fields.map((field) => (
          <div key={field.name}>
            <label className="mb-1.5 block text-xs font-medium text-[#555b64]">
              {field.label}
            </label>

            <input
              type={field.type || "text"}
              name={field.name}
              value={formData[field.name] || ""}
              onChange={handleChange}
              required={field.required}
              className={inputClass}
            />
          </div>
        ))}
      </div>

      <div>
        <label className="mb-1.5 block text-xs font-medium text-[#555b64]">
          Status
        </label>

        <select
          name="status"
          value={formData.status}
          onChange={handleChange}
          className={inputClass}
        >
          <option value="PROSPECT">Prospect</option>
          <option value="ACTIVE">Active</option>
          <option value="INACTIVE">Inactive</option>
          <option value="ARCHIVED">Archived</option>
        </select>
      </div>

      <div>
        <label className="mb-1.5 block text-xs font-medium text-[#555b64]">
          Description
        </label>

        <textarea
          name="description"
          value={formData.description || ""}
          onChange={handleChange}
          rows={3}
          className={inputClass}
        />
      </div>

      <div className="flex justify-end gap-3 border-t border-[#eeeeeb] pt-4">
        <button
          type="button"
          onClick={onCancel}
          className="border border-[#dededb] px-4 py-2 text-sm hover:bg-[#f7f7f5]"
        >
          Cancel
        </button>

        <button
          type="submit"
          disabled={saving}
          className="bg-[#263b59] px-4 py-2 text-sm text-white hover:bg-[#1d2d44] disabled:opacity-50"
        >
          {saving ? "Saving..." : business ? "Save changes" : "Create business"}
        </button>
      </div>
    </form>
  );
}
