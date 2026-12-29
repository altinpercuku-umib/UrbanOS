
import { useEffect, useMemo, useState } from "react";
import { Plus, Search, Building2, RefreshCw, Pencil, Trash2 } from "lucide-react";

import businessService from "./businessService";
import BusinessForm from "./BusinessForm";
import Modal from "../../components/common/Modal";

const statusStyles = {
  PROSPECT: "bg-amber-50 text-amber-700",
  ACTIVE: "bg-emerald-50 text-emerald-700",
  INACTIVE: "bg-gray-100 text-gray-600",
  ARCHIVED: "bg-red-50 text-red-700",
};

function StatusBadge({ status }) {
  return (
    <span className={`px-2.5 py-1 text-xs font-medium ${statusStyles[status] || statusStyles.INACTIVE}`}>
      {status}
    </span>
  );
}

export default function Businesses() {
  const [businesses, setBusinesses] = useState([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const [modalOpen, setModalOpen] = useState(false);
  const [selectedBusiness, setSelectedBusiness] = useState(null);

  const loadBusinesses = async () => {
    setLoading(true);
    setError("");

    try {
      const data = await businessService.getAll();
      setBusinesses(Array.isArray(data) ? data : data.results || []);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load businesses. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBusinesses();
  }, []);

  const filteredBusinesses = useMemo(() => {
    return businesses.filter((business) => {
      const matchesSearch =
        business.name.toLowerCase().includes(search.toLowerCase()) ||
        (business.email || "").toLowerCase().includes(search.toLowerCase()) ||
        (business.city || "").toLowerCase().includes(search.toLowerCase());

      const matchesStatus =
        statusFilter === "ALL" || business.status === statusFilter;

      return matchesSearch && matchesStatus;
    });
  }, [businesses, search, statusFilter]);

  const openCreateModal = () => {
    setSelectedBusiness(null);
    setModalOpen(true);
  };

  const openEditModal = (business) => {
    setSelectedBusiness(business);
    setModalOpen(true);
  };

  const handleSave = async (formData) => {
    setSaving(true);

    try {
      if (selectedBusiness) {
        await businessService.update(selectedBusiness.id, formData);
      } else {
        await businessService.create(formData);
      }

      setModalOpen(false);
      setSelectedBusiness(null);
      await loadBusinesses();
    } catch (err) {
      const data = err.response?.data;
      setError(
        typeof data === "object"
          ? Object.entries(data).map(([field, messages]) =>
              `${field}: ${Array.isArray(messages) ? messages.join(", ") : messages}`
            ).join(" | ")
          : "Unable to save business."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (business) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete ${business.name}?`
    );

    if (!confirmed) return;

    try {
      await businessService.delete(business.id);
      await loadBusinesses();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to delete business. Check your permissions."
      );
    }
  };

  return (
    <div className="space-y-7">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-[#92969d]">
            Workspace / Management
          </p>
          <h1 className="mt-2 text-2xl font-semibold tracking-tight text-[#20252d]">
            Businesses
          </h1>
          <p className="mt-1 text-sm text-[#777d86]">
            Manage and track your business relationships.
          </p>
        </div>

        <button
          onClick={openCreateModal}
          className="flex items-center gap-2 bg-[#263b59] px-4 py-2.5 text-sm font-medium text-white hover:bg-[#1d2d44]"
        >
          <Plus size={16} />
          Add business
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        {[
          { label: "Total businesses", value: businesses.length },
          { label: "Active", value: businesses.filter((b) => b.status === "ACTIVE").length },
          { label: "Prospects", value: businesses.filter((b) => b.status === "PROSPECT").length },
        ].map((metric) => (
          <div key={metric.label} className="border border-[#e8e8e5] bg-white p-5">
            <p className="text-sm text-[#777d86]">{metric.label}</p>
            <p className="mt-2 text-2xl font-semibold text-[#20252d]">
              {metric.value}
            </p>
          </div>
        ))}
      </div>

      <div className="border border-[#e8e8e5] bg-white">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#eeeeeb] p-4">
          <div className="relative min-w-[220px] flex-1 sm:max-w-sm">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-[#92969d]" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search businesses..."
              className="w-full border border-[#e8e8e5] py-2 pl-9 pr-3 text-sm outline-none focus:border-[#263b59]"
            />
          </div>

          <div className="flex items-center gap-2">
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="border border-[#e8e8e5] bg-white px-3 py-2 text-sm outline-none"
            >
              <option value="ALL">All statuses</option>
              <option value="PROSPECT">Prospect</option>
              <option value="ACTIVE">Active</option>
              <option value="INACTIVE">Inactive</option>
              <option value="ARCHIVED">Archived</option>
            </select>

            <button
              onClick={loadBusinesses}
              className="border border-[#e8e8e5] p-2 text-[#626872] hover:bg-[#f7f7f5]"
              title="Refresh"
            >
              <RefreshCw size={16} />
            </button>
          </div>
        </div>

        {error && (
          <div className="m-4 border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {loading ? (
          <div className="flex items-center justify-center gap-2 p-12 text-sm text-[#777d86]">
            <RefreshCw size={16} className="animate-spin" />
            Loading businesses...
          </div>
        ) : filteredBusinesses.length === 0 ? (
          <div className="flex flex-col items-center justify-center p-14 text-center">
            <Building2 size={30} className="text-[#a1a4aa]" />
            <h3 className="mt-3 text-sm font-semibold text-[#20252d]">
              No businesses found
            </h3>
            <p className="mt-1 text-sm text-[#92969d]">
              Add a business or change your search filters.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="bg-[#fafaf9] text-xs text-[#777d86]">
                <tr>
                  <th className="px-5 py-3 font-medium">Business</th>
                  <th className="px-5 py-3 font-medium">Industry</th>
                  <th className="px-5 py-3 font-medium">Location</th>
                  <th className="px-5 py-3 font-medium">Email</th>
                  <th className="px-5 py-3 font-medium">Status</th>
                  <th className="px-5 py-3 text-right font-medium">Actions</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-[#eeeeeb]">
                {filteredBusinesses.map((business) => (
                  <tr key={business.id} className="hover:bg-[#fafaf9]">
                    <td className="px-5 py-4">
                      <p className="text-sm font-medium text-[#20252d]">
                        {business.name}
                      </p>
                      <p className="mt-0.5 text-xs text-[#92969d]">
                        {business.registration_number || "No registration number"}
                      </p>
                    </td>

                    <td className="px-5 py-4 text-sm text-[#626872]">
                      {business.industry || "—"}
                    </td>

                    <td className="px-5 py-4 text-sm text-[#626872]">
                      {[business.city, business.country].filter(Boolean).join(", ") || "—"}
                    </td>

                    <td className="px-5 py-4 text-sm text-[#626872]">
                      {business.email || "—"}
                    </td>

                    <td className="px-5 py-4">
                      <StatusBadge status={business.status} />
                    </td>

                    <td className="px-5 py-4">
                      <div className="flex justify-end gap-2">
                        <button
                          onClick={() => openEditModal(business)}
                          title="Edit business"
                          className="p-2 text-[#626872] hover:bg-[#f0f3f7] hover:text-[#263b59]"
                        >
                          <Pencil size={15} />
                        </button>

                        <button
                          onClick={() => handleDelete(business)}
                          title="Delete business"
                          className="p-2 text-[#626872] hover:bg-red-50 hover:text-red-600"
                        >
                          <Trash2 size={15} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {!loading && (
          <div className="border-t border-[#eeeeeb] px-5 py-3 text-xs text-[#92969d]">
            Showing {filteredBusinesses.length} of {businesses.length} businesses
          </div>
        )}
      </div>

      {modalOpen && (
        <Modal
          title={selectedBusiness ? "Edit business" : "Add business"}
          onClose={() => setModalOpen(false)}
        >
          <BusinessForm
            business={selectedBusiness}
            onSubmit={handleSave}
            onCancel={() => setModalOpen(false)}
            saving={saving}
          />
        </Modal>
      )}
    </div>
  );
}
