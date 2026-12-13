// Enamel Utility Mode — Reference SwiftUI Screen
// Warm ivory ground, solid paper rows with 1pt hairline border,
// one primary action in the thumb zone, zero promotional clutter.
import SwiftUI

struct EnamelDocumentRow: Identifiable {
    let id: String
    let title: String
    let meta: String
}

struct EnamelLibraryView: View {
    let documents: [EnamelDocumentRow]
    let onScan: () -> Void
    let onOpen: (EnamelDocumentRow) -> Void

    private let canvas = Color(red: 0.969, green: 0.965, blue: 0.949)
    private let surface = Color.white
    private let ink = Color(red: 0.090, green: 0.125, blue: 0.188)
    private let muted = Color(red: 0.357, green: 0.392, blue: 0.447)
    private let hairline = Color(red: 0.902, green: 0.894, blue: 0.863)
    private let primary = Color(red: 0.106, green: 0.231, blue: 0.451)

    var body: some View {
        ZStack(alignment: .bottomTrailing) {
            canvas.ignoresSafeArea()

            ScrollView {
                LazyVStack(alignment: .leading, spacing: 10) {
                    Text("Documents")
                        .font(.title2.weight(.bold))
                        .foregroundStyle(ink)
                        .padding(.bottom, 6)

                    ForEach(documents) { doc in
                        Button { onOpen(doc) } label: {
                            HStack {
                                Text(doc.title)
                                    .font(.headline)
                                    .foregroundStyle(ink)
                                Spacer()
                                Text(doc.meta)
                                    .font(.caption)
                                    .foregroundStyle(muted)
                            }
                            .padding(.horizontal, 16)
                            .padding(.vertical, 14)
                            .background(
                                RoundedRectangle(cornerRadius: 14, style: .continuous)
                                    .fill(surface)
                                    .overlay(
                                        RoundedRectangle(cornerRadius: 14, style: .continuous)
                                            .stroke(hairline, lineWidth: 1)
                                    )
                            )
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(.horizontal, 16)
                .padding(.top, 16)
                .padding(.bottom, 84)
            }

            Button(action: onScan) {
                Text("Scan")
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(.white)
                    .padding(.horizontal, 22)
                    .padding(.vertical, 12)
                    .background(Capsule(style: .continuous).fill(primary))
            }
            .padding(16)
        }
    }
}
