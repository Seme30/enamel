// Enamel Optional Adapter Example — SwiftUI (Quiet Posture)
// Domain: Botanical Field Journal (completely independent of any specific app)
// Passes: python3 skills/enamel/scripts/audit.py skills/enamel/adapters/examples/quiet-swiftui.swift --mode native --strict

import SwiftUI

private enum FieldPalette {
    static let ground = Color(red: 0.965, green: 0.969, blue: 0.949)    // #F6F7F2
    static let card = Color.white
    static let ink = Color(red: 0.078, green: 0.129, blue: 0.090)       // #142117
    static let inkMuted = Color(red: 0.278, green: 0.341, blue: 0.294)  // #47574B
    static let hairline = Color(red: 0.851, green: 0.875, blue: 0.831)  // #D9DFD4
    static let primary = Color(red: 0.122, green: 0.435, blue: 0.314)   // #1F6F50
}

struct SpecimenItem: Identifiable {
    let id: String
    let name: String
    let meta: String
    let pigment: Color
}

struct FieldJournalView: View {
    let specimens: [SpecimenItem]
    let onPressLeaf: () -> Void
    let onOpenEntry: (String) -> Void

    var body: some View {
        ZStack(alignment: .bottom) {
            FieldPalette.ground
                .ignoresSafeArea()

            ScrollView {
                VStack(alignment: .leading, spacing: 10) {
                    Text("Field notes")
                        .font(.system(size: 28, weight: .bold, design: .rounded))
                        .foregroundStyle(FieldPalette.ink)
                        .padding(.bottom, 6)

                    ForEach(specimens) { item in
                        Button {
                            onOpenEntry(item.id)
                        } label: {
                            HStack(spacing: 14) {
                                Circle()
                                    .fill(item.pigment)
                                    .frame(width: 10, height: 10)

                                VStack(alignment: .leading, spacing: 2) {
                                    Text(item.name)
                                        .font(.system(size: 16, weight: .semibold))
                                        .foregroundStyle(FieldPalette.ink)
                                    Text(item.meta)
                                        .font(.system(size: 13))
                                        .foregroundStyle(FieldPalette.inkMuted)
                                }
                                Spacer()
                            }
                            .padding(.horizontal, 16)
                            .padding(.vertical, 14)
                            .background(FieldPalette.card, in: RoundedRectangle(cornerRadius: 14))
                            .overlay(
                                RoundedRectangle(cornerRadius: 14)
                                    .stroke(FieldPalette.hairline, lineWidth: 1)
                            )
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(.horizontal, 20)
                .padding(.top, 16)
                .padding(.bottom, 96)
            }

            Button(action: onPressLeaf) {
                Text("Press specimen")
                    .font(.system(size: 15, weight: .semibold))
                    .foregroundStyle(.white)
                    .frame(maxWidth: .infinity)
                    .frame(height: 52)
                    .background(FieldPalette.primary, in: RoundedRectangle(cornerRadius: 16))
            }
            .padding(.horizontal, 20)
            .padding(.bottom, 14)
        }
    }
}
